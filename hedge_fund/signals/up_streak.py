"""Up-day streak — OHLC only (Futu-safe).

Conviction rises with the length of the current consecutive up-close streak.
Distinct from momentum (path-independent lookback return) and overnight_gap
(single-session open gap).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class UpStreakModel(QuantModel):
    """Long-only consecutive up-close streak strength."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        max_lookback: int = 20,
        min_bars: int = 5,
        tilt: float = 0.5,
        scale: float = 5.0,
        min_streak: int = 1,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if max_lookback < 2:
            raise ValueError("max_lookback must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        if min_streak < 1:
            raise ValueError("min_streak must be >= 1")
        self._max_lookback = max_lookback
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._min_streak = min_streak

    @property
    def name(self) -> str:
        return "up_streak"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._max_lookback + 1
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, 2):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        closes = [float(b.close) for b in bars[-(self._max_lookback + 1) :]]
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        streak = 0
        for i in range(len(closes) - 1, 0, -1):
            if closes[i] > closes[i - 1]:
                streak += 1
            else:
                break
        if streak < self._min_streak:
            hard = 0.0
        else:
            hard = min(1.0, streak / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "streak": streak,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
                "min_streak": self._min_streak,
            },
        )
