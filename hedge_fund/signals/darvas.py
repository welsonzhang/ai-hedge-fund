"""Darvas-style box breakout — OHLC-only (Futu-safe).

Formation window sets a box high; a short confirm window must stay
*below* that high (consolidation); long when the latest close clears
the box. Distinct from donchian (proximity to rolling high) and
atr_breakout (ATR-scaled).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _darvas(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    form: int,
    confirm: int,
) -> tuple[float, float, float] | None:
    need = form + confirm + 1
    if form < 5 or confirm < 2 or len(closes) < need:
        return None
    # Layout: [formation | confirm | probe]; probe = last bar.
    form_slice = highs[-(need) : -(confirm + 1)]
    low_slice = lows[-(need) : -(confirm + 1)]
    confirm_highs = highs[-(confirm + 1) : -1]
    if len(form_slice) < form or len(low_slice) < form or len(confirm_highs) < confirm:
        return None
    box_high = max(form_slice[-form:])
    box_low = min(low_slice[-form:])
    if max(confirm_highs) >= box_high:
        return None  # never consolidated under the box
    last = closes[-1]
    width = box_high - box_low
    if width <= 0:
        return None
    excess = (last - box_high) / width
    return box_high, box_low, excess


class DarvasModel(QuantModel):
    """Long-only Darvas box breakout strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        form_days: int = 20,
        confirm_days: int = 3,
        min_bars: int = 50,
        tilt: float = 0.5,
        min_excess: float = 0.0,
        scale: float = 0.15,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if form_days < 5 or confirm_days < 2:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._form_days = form_days
        self._confirm_days = confirm_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_excess = min_excess
        self._scale = scale

    @property
    def name(self) -> str:
        return "darvas"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._form_days + self._confirm_days + 5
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
        out = _darvas(highs, lows, closes, self._form_days, self._confirm_days)
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "no_box"},
            )
        box_high, box_low, excess = out
        if excess < self._min_excess:
            hard = 0.0
        else:
            hard = min(1.0, (excess - self._min_excess) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "box_high": box_high,
                "box_low": box_low,
                "excess": excess,
                "hard": hard,
                "tilt": self._tilt,
                "min_excess": self._min_excess,
                "scale": self._scale,
                "form_days": self._form_days,
                "confirm_days": self._confirm_days,
            },
        )
