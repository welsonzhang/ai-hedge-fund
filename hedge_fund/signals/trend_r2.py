"""Trend R² — OHLC-only (Futu-safe).

OLS of log(close) vs time index: long when R² is high *and* slope > 0
(stable uptrend). Distinct from linreg (residual/z), hurst, efficiency_ratio,
and residual_sharpe.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _trend_r2(closes: list[float], lookback: int) -> tuple[float, float] | None:
    if lookback < 10 or len(closes) < lookback:
        return None
    ys = []
    for c in closes[-lookback:]:
        if c <= 0:
            return None
        ys.append(log(c))
    n = lookback
    xs = list(range(n))
    mx = (n - 1) / 2.0
    my = sum(ys) / n
    var_x = sum((x - mx) ** 2 for x in xs)
    if var_x <= 1e-18:
        return None
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = cov / var_x
    ss_tot = sum((y - my) ** 2 for y in ys)
    if ss_tot <= 1e-18:
        return None
    ss_res = sum((y - (my + slope * (x - mx))) ** 2 for x, y in zip(xs, ys))
    r2 = 1.0 - ss_res / ss_tot
    return r2, slope


class TrendR2Model(QuantModel):
    """Long-only high R² + positive slope strength."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_r2: float = 0.5,
        scale: float = 0.4,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 10:
            raise ValueError("lookback_days must be >= 10")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_r2 = min_r2
        self._scale = scale

    @property
    def name(self) -> str:
        return "trend_r2"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        closes = [float(b.close) for b in bars]
        out = _trend_r2(closes, self._lookback_days)
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "r2_undefined"},
            )
        r2, slope = out
        if slope <= 0 or r2 <= self._min_r2:
            hard = 0.0
        else:
            hard = min(1.0, (r2 - self._min_r2) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "r2": r2,
                "slope": slope,
                "hard": hard,
                "tilt": self._tilt,
                "min_r2": self._min_r2,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
