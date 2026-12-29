"""Residual efficiency ratio — OHLC-only (Futu-safe).

Kaufman ER on OLS residual returns vs SPY over lookback.
Distinct from residual_momentum (EWM resid), er_momentum (price ER),
idio_slope, residual_accel, residual_sharpe.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ols_resid(stock: list[float], bench: list[float]) -> list[float]:
    n = min(len(stock), len(bench))
    if n < 3:
        return []
    s = stock[-n:]
    b = bench[-n:]
    sr = [(s[i] / s[i - 1] - 1.0) for i in range(1, n) if s[i - 1] > 0]
    br = [(b[i] / b[i - 1] - 1.0) for i in range(1, n) if b[i - 1] > 0]
    m = min(len(sr), len(br))
    if m < 2:
        return []
    sr, br = sr[-m:], br[-m:]
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return [x - mean_s for x in sr]  # geometric fallback
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    beta = cov / var_b
    alpha = mean_s - beta * mean_b
    return [sr[i] - (alpha + beta * br[i]) for i in range(m)]


def _kaufman_er(rets: list[float], window: int) -> float:
    if len(rets) < window or window < 2:
        return 0.0
    chunk = rets[-window:]
    direction = abs(sum(chunk))
    volatility = sum(abs(x) for x in chunk)
    if volatility <= 1e-18:
        return 0.0
    return direction / volatility


class ResidualErModel(QuantModel):
    """Long when residual path is efficient (high ER) and net positive."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 63,
        er_window: int = 21,
        min_bars: int = 90,
        tilt: float = 0.5,
        min_er: float = 0.15,
        scale: float = 0.35,
        require_positive: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 20:
            raise ValueError("lookback_days must be >= 20")
        if er_window < 5:
            raise ValueError("er_window must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._er_window = er_window
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_er = min_er
        self._scale = scale
        self._require_positive = require_positive

    @property
    def name(self) -> str:
        return "residual_er"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 30
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        bench = [b for b in data_client.get_prices(self._benchmark, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need) or len(bench) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        s = [float(b.close) for b in bars]
        b = [float(x.close) for x in bench]
        resid = _ols_resid(s[-(self._lookback_days + 1) :], b[-(self._lookback_days + 1) :])
        if len(resid) < self._er_window:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_resid"},
            )
        er = _kaufman_er(resid, self._er_window)
        net = sum(resid[-self._er_window :])
        if self._require_positive and net <= 0:
            hard = 0.0
        elif er <= self._min_er:
            hard = 0.0
        else:
            hard = min(1.0, (er - self._min_er) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "er": er,
                "net": net,
                "hard": hard,
                "tilt": self._tilt,
                "min_er": self._min_er,
                "scale": self._scale,
                "er_window": self._er_window,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
