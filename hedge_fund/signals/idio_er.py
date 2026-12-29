"""Idiosyncratic efficiency — OHLC-only (Futu-safe).

Kaufman ER of stock returns divided by ER of SPY over the same window,
gated on positive residual sum. Distinct from residual_er (ER on residuals),
er_momentum (price ER alone), and idio_slope.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _rets(closes: list[float]) -> list[float]:
    out = []
    for i in range(1, len(closes)):
        if closes[i - 1] > 0:
            out.append(closes[i] / closes[i - 1] - 1.0)
    return out


def _er(rets: list[float], window: int) -> float:
    if len(rets) < window or window < 2:
        return 0.0
    chunk = rets[-window:]
    direction = abs(sum(chunk))
    volatility = sum(abs(x) for x in chunk)
    if volatility <= 1e-18:
        return 0.0
    return direction / volatility


def _ols_resid(sr: list[float], br: list[float]) -> list[float]:
    m = min(len(sr), len(br))
    if m < 2:
        return []
    sr, br = sr[-m:], br[-m:]
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return [x - mean_s for x in sr]
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    beta = cov / var_b
    alpha = mean_s - beta * mean_b
    return [sr[i] - (alpha + beta * br[i]) for i in range(m)]


class IdioErModel(QuantModel):
    """Long when stock ER exceeds SPY ER and residual net is positive."""

    investment_approach = "long_only"
    horizon_days = 42

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 42,
        er_window: int = 21,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_ratio: float = 1.1,
        scale: float = 0.5,
        require_positive_resid: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 15:
            raise ValueError("lookback_days must be >= 15")
        if er_window < 5:
            raise ValueError("er_window must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._er_window = er_window
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_ratio = min_ratio
        self._scale = scale
        self._require_positive_resid = require_positive_resid

    @property
    def name(self) -> str:
        return "idio_er"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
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
        s = [float(b.close) for b in bars[-(self._lookback_days + 1) :]]
        b = [float(x.close) for x in bench[-(self._lookback_days + 1) :]]
        sr, br = _rets(s), _rets(b)
        if len(sr) < self._er_window or len(br) < self._er_window:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_rets"},
            )
        stock_er = _er(sr, self._er_window)
        spy_er = _er(br, self._er_window)
        ratio = stock_er / spy_er if spy_er > 1e-9 else (2.0 if stock_er > 0 else 0.0)
        resid = _ols_resid(sr, br)
        net = sum(resid[-self._er_window :]) if resid else 0.0
        if self._require_positive_resid and net <= 0:
            hard = 0.0
        elif ratio < self._min_ratio:
            hard = 0.0
        else:
            hard = min(1.0, (ratio - self._min_ratio) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "stock_er": stock_er,
                "spy_er": spy_er,
                "ratio": ratio,
                "net": net,
                "hard": hard,
                "tilt": self._tilt,
                "min_ratio": self._min_ratio,
                "scale": self._scale,
                "er_window": self._er_window,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
