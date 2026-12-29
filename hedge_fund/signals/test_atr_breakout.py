"""Unit tests for AtrBreakoutModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.atr_breakout import AtrBreakoutModel


class _Bar:
    def __init__(self, time, *, high, low, close):
        self.time = time
        self.high = high
        self.low = low
        self.close = close
        self.open = close
        self.volume = 1_000_000


def test_atr_breakout_needs_near_high_and_expanding_range():
    start = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(60):
        # Quiet grind then expanding range near highs.
        if i < 50:
            high, low, close = px * 1.005, px * 0.995, px
            px *= 1.001
        else:
            high, low, close = px * 1.03, px * 0.99, px * 1.025
            px = close
        bars.append(_Bar((start + timedelta(days=i)).isoformat(), high=high, low=low, close=close))

    class Data:
        def __init__(self):
            self._bars = bars
            self.as_of = bars[-1].time

        def get_prices(self, ticker, start, end, **kw):
            return [b for b in self._bars if start <= b.time[:10] <= end]

    model = AtrBreakoutModel(lookback_days=55, atr_days=14, tilt=1.0, soft_floor=0.95, min_atr_ratio=1.2)
    sig = model.predict("AAPL", Data().as_of, Data())
    assert sig.value > 0.0
    assert sig.metadata["atr_ratio"] >= 1.2


def test_atr_breakout_rejects_bad_params():
    with pytest.raises(ValueError, match="soft_floor"):
        AtrBreakoutModel(soft_floor=1.0)
