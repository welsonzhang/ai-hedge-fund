"""Residual breadth — OHLC-only (Futu-safe).

Fraction of the last N days with positive beta-only residual, gated on
positive overall mean residual. Distinct from residual_hit (OLS with
intercept), resid_persistence (ACF), and ols_ir.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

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


class ResidBreadthModel(QuantModel):
    """Long when beta-residual hit-rate is elevated with +mean."""

    investment_approach = "long_only"
    horizon_days = 42

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 42,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_hit: float = 0.55,
        scale: float = 0.2,
        require_positive_mean: bool = True,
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
        self._min_hit = min_hit
        self._scale = scale
        self._require_positive_mean = require_positive_mean

    @property
    def name(self) -> str:
        return "resid_breadth"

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
        s = [float(b.close) for b in bars]
        b = [float(x.close) for x in bench]
        resid = _beta_resid(s[-(self._lookback_days + 1) :], b[-(self._lookback_days + 1) :])
        if len(resid) < 15:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_resid"},
            )
        hit = sum(1 for r in resid if r > 0) / len(resid)
        mean_r = sum(resid) / len(resid)
        if self._require_positive_mean and mean_r <= 0:
            hard = 0.0
        elif hit <= self._min_hit:
            hard = 0.0
        else:
            hard = min(1.0, (hit - self._min_hit) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "hit": hit,
                "mean_r": mean_r,
                "hard": hard,
                "tilt": self._tilt,
                "min_hit": self._min_hit,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
