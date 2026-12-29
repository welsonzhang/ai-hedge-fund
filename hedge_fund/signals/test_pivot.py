"""Unit tests for PivotModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.pivot import PivotModel


class _Bar:
    def __init__(self, time: str, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = c
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _below_pivot() -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    # prior: H=110 L=100 C=105 → pivot=105; today close=100 → below
    for i in range(8):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), 102, 98, 100))
    bars.append(_Bar((day0 + timedelta(days=8)).isoformat(), 110, 100, 105))
    bars.append(_Bar((day0 + timedelta(days=9)).isoformat(), 102, 98, 100))
    return bars


def _above_pivot() -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(8):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), 102, 98, 100))
    bars.append(_Bar((day0 + timedelta(days=8)).isoformat(), 110, 100, 105))
    bars.append(_Bar((day0 + timedelta(days=9)).isoformat(), 112, 108, 110))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_pivot_prefers_below_pivot():
    model = PivotModel(tilt=1.0, min_dist=0.0, scale=0.03)
    a = model.predict("AAPL", _Data(_below_pivot()).as_of, _Data(_below_pivot()))
    b = model.predict("AAPL", _Data(_above_pivot()).as_of, _Data(_above_pivot()))
    assert a.value > b.value
    assert b.value == 0.0


def test_pivot_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        PivotModel(scale=0)
