"""Unit tests for DarvasModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.darvas import DarvasModel, _darvas


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _box_then_break() -> list[_Bar]:
    """Form a flat box then break above."""
    day0 = date(2024, 1, 1)
    bars: list[_Bar] = []
    # warmup
    for i in range(10):
        px = 90.0 + i
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, px + 1, px - 1, px))
    # formation: highs capped at 100
    for i in range(20):
        d = day0 + timedelta(days=10 + i)
        bars.append(_Bar(d.isoformat(), 98.0, 100.0, 95.0, 97.0))
    # confirm: stay under 100
    for i in range(3):
        d = day0 + timedelta(days=30 + i)
        bars.append(_Bar(d.isoformat(), 97.0, 99.0, 96.0, 98.0))
    # breakout
    d = day0 + timedelta(days=33)
    bars.append(_Bar(d.isoformat(), 99.0, 105.0, 98.0, 104.0))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_darvas_helper_breakout():
    bars = _box_then_break()
    highs = [b.high for b in bars]
    lows = [b.low for b in bars]
    closes = [b.close for b in bars]
    out = _darvas(highs, lows, closes, 20, 3)
    assert out is not None
    box_high, box_low, excess = out
    assert box_high == 100.0
    assert excess > 0


def test_darvas_emits_on_breakout():
    model = DarvasModel(tilt=1.0, min_excess=0.0, scale=0.5, min_bars=30)
    data = _Data(_box_then_break())
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert sig.metadata["excess"] > 0
    assert 0.0 < sig.value <= 1.0


def test_darvas_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        DarvasModel(scale=0)
