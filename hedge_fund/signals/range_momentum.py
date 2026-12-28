"""Range momentum — OHLC only (Futu-safe).

Conviction rises when the average true-ish bar range (high−low) is expanding
vs an earlier half-window (second-half mean range > first-half). Distinct from
atr_ratio (single-bar vs ATR) and return_accel (price return halves).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class RangeMomentumModel(QuantModel):
    """Long-only expanding high−low range strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 20,
        tilt: float = 0.5,
        scale: float = 0.5,
        require_expand: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 4:
            raise ValueError("lookback_days must be >= 4")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._require_expand = require_expand

    @property
    def name(self) -> str:
        return "range_momentum"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days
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
        ranges: list[float] = []
        for b in bars[-need:]:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            if h <= 0 or l <= 0 or h < l:
                continue
            ranges.append(h - l)
        if len(ranges) < 4:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        mid = len(ranges) // 2
        first = sum(ranges[:mid]) / mid
        second = sum(ranges[mid:]) / (len(ranges) - mid)
        if first <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_range"},
            )
        expand = second / first - 1.0
        if self._require_expand and expand <= 0:
            hard = 0.0
        else:
            hard = min(1.0, max(0.0, expand / self._scale))
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "first_range": first,
                "second_range": second,
                "expand": expand,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
            },
        )
