"""Unit tests for StochasticModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.stochastic import StochasticModel


class _Bar:
    def __init__(self, time: str, close: float, *, high: float, low: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = high
        self.low = low
        self.volume = 1_000_000


def _path_oversold() -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(30):
        d = (day0 + timedelta(days=i)).isoformat()
        # range 90-110; last close near low
        close = 91.0 if i == 29 else 100.0
        bars.append(_Bar(d, close, high=110.0, low=90.0))
    return bars


def _path_overbought() -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(30):
        d = (day0 + timedelta(days=i)).isoformat()
        close = 109.0 if i == 29 else 100.0
        bars.append(_Bar(d, close, high=110.0, low=90.0))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_stochastic_prefers_oversold():
    model = StochasticModel(lookback_days=14, tilt=1.0, max_k=0.30, scale=0.30)
    a = model.predict("AAPL", _Data(_path_oversold()).as_of, _Data(_path_oversold()))
    b = model.predict("AAPL", _Data(_path_overbought()).as_of, _Data(_path_overbought()))
    assert a.value > b.value
    assert b.value == 0.0


def test_stochastic_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        StochasticModel(scale=0)
