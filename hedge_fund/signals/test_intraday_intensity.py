"""Unit tests for IntradayIntensityModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.intraday_intensity import IntradayIntensityModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _near_high(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        o = px
        h = px * 1.02
        l = px * 0.99
        c = px * 1.018
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, h, l, c))
        px = c
    return bars


def _near_low(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        o = px
        h = px * 1.01
        l = px * 0.98
        c = px * 0.982
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, h, l, c))
        px = c
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_ii_prefers_closes_near_high():
    model = IntradayIntensityModel(lookback_days=14, tilt=1.0, min_ii=0.0, scale=0.5)
    a = model.predict("AAPL", _Data(_near_high(30)).as_of, _Data(_near_high(30)))
    b = model.predict("AAPL", _Data(_near_low(30)).as_of, _Data(_near_low(30)))
    assert a.value > b.value
    assert b.value == 0.0


def test_ii_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        IntradayIntensityModel(scale=0)
