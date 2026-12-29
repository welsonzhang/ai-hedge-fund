"""Unit tests for SinewaveModel."""

from __future__ import annotations

from datetime import date, timedelta
from math import sin

import pytest

from hedge_fund.signals.sinewave import SinewaveModel, _sinewave


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(n):
        px = 100.0 + 5.0 * sin(i / 8.0) + 0.05 * i
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_sinewave_helper_finite():
    closes = [100.0 + 5.0 * sin(i / 8.0) + 0.05 * i for i in range(100)]
    out = _sinewave(closes)
    assert out is not None
    sine, lead = out
    assert -1.0 <= sine <= 1.0
    assert -1.0 <= lead <= 1.0


def test_sinewave_emits_finite():
    model = SinewaveModel(tilt=1.0, min_sine=-1.0, scale=1.0)
    data = _Data(_series(120))
    up = model.predict("AAPL", data.as_of, data)
    assert not up.metadata.get("abstained")
    assert "sine" in up.metadata
    assert 0.0 <= up.value <= 1.0


def test_sinewave_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        SinewaveModel(scale=0)
