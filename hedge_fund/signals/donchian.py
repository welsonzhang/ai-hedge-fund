"""Donchian / channel-breakout strength — prices only (Futu-safe).

Conviction rises as close approaches the lookback high (classic turtle-style
breakout proximity). Distinct from residual/absolute momentum: it cares about
the path high, not the total return vs a benchmark.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel

_DONCHIAN_TILT = 0.5


class DonchianModel(QuantModel):
    """Long-only breakout proximity vs the lookback high."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 55,
        min_bars: int = 40,
        tilt: float = _DONCHIAN_TILT,
        soft_floor: float = 0.90,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if not 0.0 < soft_floor < 1.0:
            raise ValueError("soft_floor must be in (0, 1)")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._soft_floor = soft_floor

    @property
    def name(self) -> str:
        return "donchian"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        start = (
            date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 3)
        ).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, self._lookback_days):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        window = bars[-self._lookback_days :]
        highs = [
            float(getattr(b, "high", b.close) or b.close)
            for b in window
            if b.close > 0
        ]
        closes = [b.close for b in window if b.close > 0]
        if len(closes) < self._lookback_days or len(highs) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        # True Donchian: channel high from bar highs; proximity from last close.
        high = max(highs)
        last = closes[-1]
        proximity = last / high if high > 0 else 0.0
        # Map [soft_floor, 1] → [0, 1]; below soft_floor → hard 0.
        if proximity < self._soft_floor:
            hard = 0.0
        else:
            hard = (proximity - self._soft_floor) / (1.0 - self._soft_floor)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "lookback_high": high,
                "close": last,
                "proximity": proximity,
                "hard": hard,
                "tilt": self._tilt,
                "soft_floor": self._soft_floor,
                "bars": len(closes),
            },
        )
