"""Unit tests for VolOscModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vol_osc import VolOscModel


class _Bar:
    def __init__(self, time: str, v: float) -> None:
        self.time = time
        self.open = 100.0
        self.high = 101.0
        self.low = 99.0
        self.close = 100.0
        self.volume = v


def _vols(n: int, early: float, late: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(n):
        v = early if i < n // 2 else late
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), v))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_vol_osc_prefers_volume_surge():
    model = VolOscModel(tilt=1.0, min_vo=0.0, scale=0.30)
    surge = model.predict("AAPL", _Data(_vols(50, 1e6, 3e6)).as_of, _Data(_vols(50, 1e6, 3e6)))
    dry = model.predict("AAPL", _Data(_vols(50, 3e6, 1e6)).as_of, _Data(_vols(50, 3e6, 1e6)))
    assert surge.value > dry.value
    assert dry.value == 0.0


def test_vol_osc_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VolOscModel(scale=0)
