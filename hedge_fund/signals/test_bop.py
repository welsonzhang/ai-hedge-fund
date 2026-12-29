"""Unit tests for BopModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.bop import BopModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _bull_path(n: int) -> list[_Bar]:
    """Closes near highs of each bar (buyers win)."""
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        o = px
        h = px * 1.02
        l = px * 0.99
        c = px * 1.015
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, h, l, c))
        px = c
    return bars


def _bear_path(n: int) -> list[_Bar]:
    """Closes near lows of each bar (sellers win)."""
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        o = px
        h = px * 1.01
        l = px * 0.98
        c = px * 0.985
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, h, l, c))
        px = c
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_bop_prefers_buyer_bars():
    bull = _bull_path(40)
    bear = _bear_path(40)
    model = BopModel(smooth_days=14, tilt=1.0, min_bop=0.0, scale=0.5)
    a = model.predict("AAPL", _Data(bull).as_of, _Data(bull))
    b = model.predict("AAPL", _Data(bear).as_of, _Data(bear))
    assert a.value > b.value
    assert b.value == 0.0


def test_bop_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        BopModel(scale=0)
