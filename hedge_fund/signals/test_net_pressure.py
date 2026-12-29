"""Unit tests for NetPressureModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.net_pressure import NetPressureModel, _net_pressure


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float, v: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = v


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_net_pressure_helper():
    # closes near highs → positive pressure
    p = _net_pressure(
        highs=[10, 11, 12, 13, 14] * 4,
        lows=[8, 9, 10, 11, 12] * 4,
        closes=[9.8, 10.8, 11.8, 12.8, 13.8] * 4,
        vols=[1e6] * 20,
    )
    assert p is not None
    assert p > 0


def test_net_pressure_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(60):
        o = px
        h = px * 1.02
        l = px * 0.99
        c = px * 1.015  # close near high
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, h, l, c, 1_000_000.0 + i * 1000))
        px = c
    model = NetPressureModel(tilt=1.0, min_pressure=0.0, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "net_pressure" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_net_pressure_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        NetPressureModel(scale=0)
