"""Unit tests for ConnorsRsiModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.connors_rsi import ConnorsRsiModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _crash_then_flat(n: int = 130) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        if i < n - 5:
            px *= 1.001
        else:
            px *= 0.92  # sharp washout at end
    return bars


def _rally(n: int = 130) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.01
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_connors_rsi_prefers_washout():
    model = ConnorsRsiModel(tilt=1.0, max_crsi=20.0, scale=20.0)
    a = model.predict("AAPL", _Data(_crash_then_flat()).as_of, _Data(_crash_then_flat()))
    b = model.predict("AAPL", _Data(_rally()).as_of, _Data(_rally()))
    assert a.value > b.value
    assert b.value == 0.0


def test_connors_rsi_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ConnorsRsiModel(scale=0)
