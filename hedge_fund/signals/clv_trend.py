"""CLV trend — OHLC-only (Futu-safe).

Linear slope of daily close-location-value over lookback.
Distinct from closing_strength (level), net_pressure, volume_thrust,
and body_momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _clv(h: float, l: float, c: float) -> float:
    rng = h - l
    if rng <= 1e-12:
        return 0.0
    return (2.0 * (c - l) / rng) - 1.0


def _slope(xs: list[float]) -> float:
    n = len(xs)
    if n < 3:
        return 0.0
    mean_x = (n - 1) / 2.0
    mean_y = sum(xs) / n
    num = sum((i - mean_x) * (xs[i] - mean_y) for i in range(n))
    den = sum((i - mean_x) ** 2 for i in range(n))
    if den <= 1e-18:
        return 0.0
    return num / den


class ClvTrendModel(QuantModel):
    """Long when CLV slope is positive and above a floor."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_slope: float = 0.005,
        scale: float = 0.02,
        require_positive_level: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_slope = min_slope
        self._scale = scale
        self._require_positive_level = require_positive_level

    @property
    def name(self) -> str:
        return "clv_trend"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 5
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
        window = bars[-self._lookback_days :]
        series = [_clv(float(b.high), float(b.low), float(b.close)) for b in window]
        slope = _slope(series)
        level = series[-1]
        if self._require_positive_level and level <= 0:
            hard = 0.0
        elif slope <= self._min_slope:
            hard = 0.0
        else:
            hard = min(1.0, (slope - self._min_slope) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "slope": slope,
                "level": level,
                "hard": hard,
                "tilt": self._tilt,
                "min_slope": self._min_slope,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
