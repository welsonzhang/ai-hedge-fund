"""Unit tests for RangeExpansionModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.range_expansion import RangeExpansionModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_range_expansion_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(50):
        # quiet bars then a big up-close expansion
        if i < 45:
            bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, px + 0.5, px - 0.5, px + 0.1))
            px += 0.1
        else:
            bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, px + 3.0, px - 0.2, px + 2.8))
            px += 2.5
    model = RangeExpansionModel(tilt=1.0, min_ratio=1.0, scale=2.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "range_ratio" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_range_expansion_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        RangeExpansionModel(scale=0)


def test_range_expansion_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        RangeExpansionModel(lookback_days=2)
