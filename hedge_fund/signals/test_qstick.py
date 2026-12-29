"""Unit tests for QstickModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.qstick import QstickModel


class _Bar:
    def __init__(self, time: str, o: float, c: float) -> None:
        self.time = time
        self.open = o
        self.close = c
        self.high = max(o, c) * 1.01
        self.low = min(o, c) * 0.99
        self.volume = 1_000_000.0


def _red_path(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 120.0
    for i in range(n):
        o = px
        c = px * 0.99
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, c))
        px = c
    return bars


def _green_path(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        o = px
        c = px * 1.01
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, c))
        px = c
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_qstick_prefers_red_bars():
    red = _red_path(30)
    green = _green_path(30)
    model = QstickModel(lookback_days=10, tilt=1.0, max_qstick=0.0, scale=2.0)
    a = model.predict("AAPL", _Data(red).as_of, _Data(red))
    b = model.predict("AAPL", _Data(green).as_of, _Data(green))
    assert a.value > b.value
    assert b.value == 0.0


def test_qstick_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        QstickModel(scale=0)
