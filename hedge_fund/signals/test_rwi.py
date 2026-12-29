"""Unit tests for RwiModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.rwi import RwiModel


class _Bar:
    def __init__(self, time: str, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = c
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _strong_up(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px * 1.03, px * 0.995, px * 1.02))
        px *= 1.02
    return bars


def _chop(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px * 1.005, px * 0.995, px))
        px *= 1.0001
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_rwi_prefers_strong_trend():
    model = RwiModel(tilt=1.0, min_rwi=1.0, scale=1.0)
    a = model.predict("AAPL", _Data(_strong_up(40)).as_of, _Data(_strong_up(40)))
    b = model.predict("AAPL", _Data(_chop(40)).as_of, _Data(_chop(40)))
    assert a.value > b.value
    assert b.value == 0.0


def test_rwi_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        RwiModel(scale=0)
