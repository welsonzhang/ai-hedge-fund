"""Short upper wick — OHLC only (Futu-safe).

Conviction rises when the upper wick is small relative to the bar range
((high − max(open, close)) / (high − low) is low), i.e. little rejection at
the highs. Distinct from lower_wick (buying hammer) and body_ratio (body size).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class ShortUpperWickModel(QuantModel):
    """Long-only small upper-wick (acceptance at highs)."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        lookback_days: int = 5,
        min_bars: int = 5,
        tilt: float = 0.5,
        max_upper: float = 0.25,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 1:
            raise ValueError("lookback_days must be >= 1")
        if not 0.0 < max_upper <= 1.0:
            raise ValueError("max_upper must be in (0, 1]")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_upper = max_upper

    @property
    def name(self) -> str:
        return "short_upper_wick"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 4)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        uppers: list[float] = []
        for b in bars[-need:]:
            o = float(getattr(b, "open", b.close) or b.close)
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            if o <= 0 or h <= 0 or l <= 0 or c <= 0 or h < l:
                continue
            span = h - l
            body_hi = max(o, c)
            upper = (h - body_hi) / span if span > 1e-12 else 0.0
            uppers.append(max(0.0, min(1.0, upper)))
        if not uppers:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        avg = sum(uppers) / len(uppers)
        if avg > self._max_upper:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_upper - avg) / self._max_upper)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "avg_upper": avg,
                "hard": hard,
                "tilt": self._tilt,
                "max_upper": self._max_upper,
            },
        )
