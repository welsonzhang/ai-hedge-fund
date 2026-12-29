"""Acceleration Bands distance — OHLC-only (Futu-safe).

Upper = SMA(high*(1+factor*(H-L)/(H+L))); long when (close − upper) / close
is *above* a floor (breakout above accel band). Distinct from bollinger_z,
keltner, donchian, and atr_breakout.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _accel_upper(highs: list[float], lows: list[float], period: int, factor: float) -> float | None:
    if period < 2 or len(highs) < period or len(lows) != len(highs):
        return None
    vals = []
    for h, l in zip(highs[-period:], lows[-period:]):
        denom = h + l
        if denom < 1e-12:
            vals.append(h)
        else:
            vals.append(h * (1.0 + factor * (h - l) / denom))
    return sum(vals) / period


class AccelBandsModel(QuantModel):
    """Long-only Acceleration Bands breakout strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        factor: float = 2.0,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2 or factor <= 0:
            raise ValueError("invalid params")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._factor = factor
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "accel_bands"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 10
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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        closes = [float(b.close) for b in bars]
        upper = _accel_upper(highs, lows, self._lookback_days, self._factor)
        c = closes[-1]
        if upper is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ab_undefined"},
            )
        dist = (c - upper) / c
        if dist < self._min_dist:
            hard = 0.0
        else:
            hard = min(1.0, (dist - self._min_dist) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "dist": dist,
                "upper": upper,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "factor": self._factor,
            },
        )
