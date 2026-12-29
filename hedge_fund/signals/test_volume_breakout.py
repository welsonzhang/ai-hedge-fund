"""Unit tests for VolumeBreakoutModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.volume_breakout import VolumeBreakoutModel


class _Bar:
    def __init__(self, time: str, c: float, v: float, hi: float | None = None, lo: float | None = None) -> None:
        self.time = time
        self.open = c
        self.high = hi if hi is not None else c + 1.0
        self.low = lo if lo is not None else c - 1.0
        self.close = c
        self.volume = v


class _Data:
    def __init__(self, stock: list[_Bar]) -> None:
        self._stock = stock
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._stock if start <= b.time[:10] <= end]


def test_volume_breakout_emits():
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(40):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), 100.0 + i * 0.1, 1_000_000.0))
    # last bar: high volume + close near high
    bars[-1] = _Bar(bars[-1].time, 110.0, 3_000_000.0, hi=110.0, lo=100.0)
    model = VolumeBreakoutModel(tilt=1.0, min_rel_vol=1.2, min_clv=0.5, scale=2.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "rel_vol" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_volume_breakout_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VolumeBreakoutModel(scale=0)


def test_volume_breakout_low_volume_zero():
    day0 = date(2024, 1, 1)
    bars = [_Bar((day0 + timedelta(days=i)).isoformat(), 100.0, 1_000_000.0) for i in range(40)]
    model = VolumeBreakoutModel(tilt=1.0, min_rel_vol=1.5, min_clv=0.5)
    sig = model.predict("AAPL", bars[-1].time, _Data(bars))
    assert not sig.metadata.get("abstained")
    assert sig.value == 0.0
