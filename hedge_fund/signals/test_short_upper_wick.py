"""Unit tests for ShortUpperWickModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.short_upper_wick import ShortUpperWickModel


class _Bar:
    def __init__(self, time: str, *, open: float, high: float, low: float, close: float) -> None:
        self.time = time
        self.open = open
        self.high = high
        self.low = low
        self.close = close
        self.volume = 1_000_000


def _bars(specs: list[tuple[float, float, float, float]]) -> list[_Bar]:
    start = date(2024, 1, 1)
    return [
        _Bar((start + timedelta(days=i)).isoformat(), open=o, high=h, low=l, close=c)
        for i, (o, h, l, c) in enumerate(specs)
    ]


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_short_upper_wick_prefers_acceptance():
    accept = _bars([(100, 101, 99, 100.8)] * 5)  # tiny upper
    reject = _bars([(100, 110, 99, 100.2)] * 5)  # long upper
    model = ShortUpperWickModel(lookback_days=5, tilt=1.0, max_upper=0.25)
    a = model.predict("AAPL", _Data(accept).as_of, _Data(accept))
    b = model.predict("AAPL", _Data(reject).as_of, _Data(reject))
    assert a.value > b.value
    assert b.value == 0.0


def test_short_upper_wick_rejects_bad_floor():
    with pytest.raises(ValueError, match="max_upper"):
        ShortUpperWickModel(max_upper=0)
