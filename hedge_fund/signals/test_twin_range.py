"""Unit tests for TwinRangeModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.twin_range import TwinRangeModel, _twin_range


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c * 1.01
        self.low = c * 0.99
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_twin_range_helper_uptrend():
    bars = _series(80, 0.01)
    highs = [b.high for b in bars]
    lows = [b.low for b in bars]
    closes = [b.close for b in bars]
    excess = _twin_range(highs, lows, closes, 27, 1.5)
    assert excess is not None
    assert excess > -2.0  # not deeply below on strong uptrend


def test_twin_range_emits_finite():
    model = TwinRangeModel(tilt=1.0, min_excess=-1.0, scale=1.0)
    data = _Data(_series(90, 0.01))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "excess" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_twin_range_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        TwinRangeModel(scale=0)
