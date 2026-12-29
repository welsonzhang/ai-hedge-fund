"""Overnight gap continuation — OHLC only (Futu-safe).

Conviction rises with a positive open gap vs the prior close (close_t / close_{t-1}
proxy when open is missing: use today's open if present). Distinct from lookback
momentum: reacts to the latest session gap only.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel

_GAP_TILT = 0.5


class OvernightGapModel(QuantModel):
    """Long-only overnight gap strength."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        min_bars: int = 5,
        tilt: float = _GAP_TILT,
        scale: float = 0.02,
        require_up_day: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._require_up_day = require_up_day

    @property
    def name(self) -> str:
        return "overnight_gap"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        start = (date_cls.fromisoformat(date) - timedelta(days=30)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, 2):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        prev, last = bars[-2], bars[-1]
        prev_close = float(prev.close)
        open_px = float(getattr(last, "open", last.close) or last.close)
        close_px = float(last.close)
        if prev_close <= 0 or open_px <= 0 or close_px <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        gap = open_px / prev_close - 1.0
        up_day = close_px >= open_px
        ok = gap > 0.0 and ((not self._require_up_day) or up_day)
        hard = 0.0 if not ok else min(1.0, gap / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "gap": gap,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
                "up_day": up_day,
                "require_up_day": self._require_up_day,
            },
        )
