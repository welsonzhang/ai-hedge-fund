"""Unit tests for CyberCycleModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.cyber_cycle import CyberCycleModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _crash(n: int = 60) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 0.98 if i >= n - 8 else 1.001
    return bars


def _rally(n: int = 60) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.02 if i >= n - 8 else 1.001
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_cyber_cycle_prefers_washout():
    model = CyberCycleModel(tilt=1.0, max_cycle=0.0, scale=0.5)
    a = model.predict("AAPL", _Data(_crash()).as_of, _Data(_crash()))
    b = model.predict("AAPL", _Data(_rally()).as_of, _Data(_rally()))
    assert a.value > b.value
    assert b.value == 0.0


def test_cyber_cycle_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        CyberCycleModel(scale=0)
