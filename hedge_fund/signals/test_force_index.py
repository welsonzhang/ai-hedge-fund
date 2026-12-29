"""Unit tests for ForceIndexModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.force_index import ForceIndexModel


class _Bar:
    def __init__(self, time: str, close: float, volume: float = 1_000_000.0) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.01
        self.low = close * 0.99
        self.volume = volume


def _path(n: int, start_px: float, end_px: float, *, vol: float = 1_000_000.0) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(n):
        t = i / max(1, n - 1)
        px = start_px + (end_px - start_px) * t
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, volume=vol))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_force_index_prefers_selloff():
    down = _path(40, 130.0, 90.0, vol=2_000_000.0)
    up = _path(40, 90.0, 130.0, vol=2_000_000.0)
    model = ForceIndexModel(lookback_days=13, tilt=1.0, max_fi=0.0, scale=0.05)
    a = model.predict("AAPL", _Data(down).as_of, _Data(down))
    b = model.predict("AAPL", _Data(up).as_of, _Data(up))
    assert a.value > b.value
    assert b.value == 0.0


def test_force_index_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ForceIndexModel(scale=0)
