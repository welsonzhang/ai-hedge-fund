"""Unit tests for GapThrustModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.gap_thrust import GapThrustModel, _gap_thrust


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _thrust_bars() -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(40):
        d = (day0 + timedelta(days=i)).isoformat()
        bars.append(_Bar(d, px, px * 1.01, px * 0.99, px))
        px *= 1.002
    # gap up + close near high
    d = (day0 + timedelta(days=40)).isoformat()
    prev = bars[-1].close
    o = prev * 1.02
    bars.append(_Bar(d, o, o * 1.01, o * 0.995, o * 1.008))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_gap_thrust_helper():
    bars = _thrust_bars()
    opens = [b.open for b in bars]
    highs = [b.high for b in bars]
    lows = [b.low for b in bars]
    closes = [b.close for b in bars]
    out = _gap_thrust(opens, highs, lows, closes)
    assert out is not None
    gap, thrust = out
    assert gap > 0.01
    assert thrust > 0.5


def test_gap_thrust_emits():
    model = GapThrustModel(tilt=1.0, min_gap=0.0, min_thrust=0.0, scale=0.05)
    data = _Data(_thrust_bars())
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert 0.0 <= sig.value <= 1.0


def test_gap_thrust_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        GapThrustModel(scale=0)
