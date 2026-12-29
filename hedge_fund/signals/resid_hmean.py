"""Residual harmonic-ish soft mean — OHLC-only (Futu-safe).

Soft-clipped residual location: mean of tanh-scaled beta residuals
(outlier-damped without hard trim). Distinct from resid_trim, resid_winsor,
resid_median, and resid_ewm.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import tanh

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


class ResidHmeanModel(QuantModel):
    """Long when tanh-damped residual mean exceeds a floor."""

    investment_approach = "long_only"
    horizon_days = 42

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 42,
        damp: float = 50.0,
        min_bars: int = 70,
        tilt: float = 0.5,
        min_mean: float = 0.0006,
        scale: float = 0.0025,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 15:
            raise ValueError("lookback_days must be >= 15")
        if damp <= 0:
            raise ValueError("damp must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._damp = damp
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_mean = min_mean
        self._scale = scale

    @property
    def name(self) -> str:
        return "resid_hmean"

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
        # Map tanh(damp * r) / damp ≈ r for small r; soft-clips outliers.
        soft = [tanh(self._damp * r) / self._damp for r in resid]
        mean_s = sum(soft) / len(soft)
        if mean_s <= self._min_mean:
            hard = 0.0
        else:
            hard = min(1.0, (mean_s - self._min_mean) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "soft_mean": mean_s,
                "hard": hard,
                "tilt": self._tilt,
                "min_mean": self._min_mean,
                "scale": self._scale,
                "damp": self._damp,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
