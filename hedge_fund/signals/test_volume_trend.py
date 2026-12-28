"""Unit tests for VolumeTrendModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.volume_trend import VolumeTrendModel


class _Bar:
    def __init__(self, time: str, close: float, volume: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.01
        self.low = close * 0.99
        self.volume = volume


def _path(n: int, *, vol_start: float, vol_end: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(n):
        t = i / max(1, n - 1)
        vol = vol_start + (vol_end - vol_start) * t
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), 100.0, vol))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_volume_trend_prefers_rising_volume():
    rising = _path(40, vol_start=1e5, vol_end=5e5)
    falling = _path(40, vol_start=5e5, vol_end=1e5)
    model = VolumeTrendModel(tilt=1.0, scale=0.5, min_ratio=1.0)
    a = model.predict("AAPL", _Data(rising).as_of, _Data(rising))
    b = model.predict("AAPL", _Data(falling).as_of, _Data(falling))
    assert a.value > b.value
    assert b.value == 0.0


def test_volume_trend_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VolumeTrendModel(scale=0)
