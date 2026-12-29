"""Mid OLS residual Sortino — OHLC-only (Futu-safe).

Beta-residual Sortino at lookback 42d. Distinct from ols_sortino (63d),
ols_sortino_fast (21d), and ols_ir_mid.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _beta_resid(stock: list[float], bench: list[float]) -> list[float]:
    n = min(len(stock), len(bench))
    if n < 3:
        return []
    s, b = stock[-n:], bench[-n:]
    sr, br = [], []
    for i in range(1, n):
        if s[i - 1] > 0 and b[i - 1] > 0:
            sr.append(s[i] / s[i - 1] - 1.0)
            br.append(b[i] / b[i - 1] - 1.0)
    m = len(sr)
    if m < 2:
        return []
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return list(sr)
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    beta = cov / var_b
    return [sr[i] - beta * br[i] for i in range(m)]


class OlsSortinoMidModel(QuantModel):
    """Long when mid-window beta-residual Sortino exceeds a floor."""

    investment_approach = "long_only"
    horizon_days = 42

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 42,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_sortino: float = 0.09,
        scale: float = 0.28,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 15:
            raise ValueError("lookback_days must be >= 15")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_sortino = min_sortino
        self._scale = scale

    @property
    def name(self) -> str:
        return "ols_sortino_mid"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 25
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
        resid = _beta_resid(s[-(self._lookback_days + 1) :], b[-(self._lookback_days + 1) :])
        if len(resid) < 12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_resid"},
            )
        mean_r = sum(resid) / len(resid)
        downside = [min(0.0, r) for r in resid]
        dvar = sum(x * x for x in downside) / len(resid)
        ddev = sqrt(dvar)
        if ddev <= 1e-18:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_downside"},
            )
        sortino = mean_r / ddev
        if sortino <= self._min_sortino:
            hard = 0.0
        else:
            hard = min(1.0, (sortino - self._min_sortino) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "sortino": sortino,
                "mean_r": mean_r,
                "downside_dev": ddev,
                "hard": hard,
                "tilt": self._tilt,
                "min_sortino": self._min_sortino,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
