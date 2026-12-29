"""Residual vol contraction — OHLC-only (Futu-safe).

Long when short-window beta-residual vol is below long-window vol and mean
residual is positive. Distinct from vol_contraction, atr_squeeze_mom,
residual_vol, and ols_ir.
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


def _vol(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    mean = sum(xs) / len(xs)
    return sqrt(sum((x - mean) ** 2 for x in xs) / len(xs))


class ResidVolContractModel(QuantModel):
    """Long when residual vol contracts with positive mean residual."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 63,
        short_days: int = 21,
        min_bars: int = 90,
        tilt: float = 0.5,
        max_ratio: float = 0.85,
        min_mean: float = 0.0004,
        scale: float = 0.35,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 30:
            raise ValueError("lookback_days must be >= 30")
        if short_days < 5 or short_days >= lookback_days:
            raise ValueError("short_days must be in [5, lookback_days)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._short_days = short_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_ratio = max_ratio
        self._min_mean = min_mean
        self._scale = scale

    @property
    def name(self) -> str:
        return "resid_vol_contract"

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
        resid = _beta_resid(s[-(self._lookback_days + 1) :], b[-(self._lookback_days + 1) :])
        if len(resid) < self._lookback_days // 2:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_resid"},
            )
        mean_r = sum(resid) / len(resid)
        short_v = _vol(resid[-self._short_days :])
        long_v = _vol(resid)
        if long_v <= 1e-18:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_long_vol"},
            )
        ratio = short_v / long_v
        if mean_r < self._min_mean or ratio >= self._max_ratio:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_ratio - ratio) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ratio": ratio,
                "short_vol": short_v,
                "long_vol": long_v,
                "mean_r": mean_r,
                "hard": hard,
                "tilt": self._tilt,
                "max_ratio": self._max_ratio,
                "min_mean": self._min_mean,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "short_days": self._short_days,
                "benchmark": self._benchmark,
            },
        )
