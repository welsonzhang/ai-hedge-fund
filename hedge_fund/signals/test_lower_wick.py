"""Unit tests for LowerWickModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.lower_wick import LowerWickModel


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


def test_lower_wick_prefers_long_lower_wicks():
    hammer = _bars([(100, 102, 90, 101)] * 5)  # long lower wick
    no_wick = _bars([(100, 110, 100, 109)] * 5)  # no lower wick
    model = LowerWickModel(lookback_days=5, tilt=1.0, min_wick=0.2)
    a = model.predict("AAPL", _Data(hammer).as_of, _Data(hammer))
    b = model.predict("AAPL", _Data(no_wick).as_of, _Data(no_wick))
    assert a.value > b.value
    assert b.value == 0.0


def test_lower_wick_rejects_bad_floor():
    with pytest.raises(ValueError, match="min_wick"):
        LowerWickModel(min_wick=1.0)
