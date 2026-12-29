"""Unit tests for HeikinModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.heikin import HeikinModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _trend(n: int, up: bool) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        if up:
            o, h, l, c = px, px * 1.02, px * 0.995, px * 1.015
        else:
            o, h, l, c = px, px * 1.005, px * 0.98, px * 0.985
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, h, l, c))
        px = c
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_heikin_prefers_uptrend():
    model = HeikinModel(tilt=1.0, min_roc=0.0, scale=0.08)
    a = model.predict("AAPL", _Data(_trend(50, True)).as_of, _Data(_trend(50, True)))
    b = model.predict("AAPL", _Data(_trend(50, False)).as_of, _Data(_trend(50, False)))
    assert a.value > b.value
    assert b.value == 0.0


def test_heikin_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        HeikinModel(scale=0)
