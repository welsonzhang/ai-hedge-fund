"""Unit tests for SmiModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.smi import SmiModel


class _Bar:
    def __init__(self, time: str, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = c
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _near_low(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        h, l, c = px * 1.02, px * 0.97, px * 0.975
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), h, l, c))
        px *= 0.995
    return bars


def _near_high(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        h, l, c = px * 1.03, px * 0.98, px * 1.025
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), h, l, c))
        px *= 1.005
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_smi_prefers_oversold():
    model = SmiModel(tilt=1.0, max_smi=-20.0, scale=40.0)
    a = model.predict("AAPL", _Data(_near_low(80)).as_of, _Data(_near_low(80)))
    b = model.predict("AAPL", _Data(_near_high(80)).as_of, _Data(_near_high(80)))
    assert a.value > b.value
    assert b.value == 0.0


def test_smi_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        SmiModel(scale=0)
