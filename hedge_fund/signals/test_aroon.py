"""Unit tests for AroonModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.aroon import AroonModel


class _Bar:
    def __init__(self, time: str, close: float, high: float | None = None) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close if high is None else high
        self.low = close * 0.99
        self.volume = 1_000_000.0


def _rising(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    return [
        _Bar((day0 + timedelta(days=i)).isoformat(), 100.0 + i, high=100.0 + i + 1)
        for i in range(n)
    ]


def _falling(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    return [
        _Bar((day0 + timedelta(days=i)).isoformat(), 200.0 - i, high=200.0 - i + 0.5)
        for i in range(n)
    ]


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_aroon_prefers_fresh_highs():
    up = _rising(40)
    down = _falling(40)
    model = AroonModel(lookback_days=25, tilt=1.0, min_aroon=50.0, scale=50.0)
    a = model.predict("AAPL", _Data(up).as_of, _Data(up))
    b = model.predict("AAPL", _Data(down).as_of, _Data(down))
    assert a.value > b.value
    assert b.value == 0.0


def test_aroon_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        AroonModel(scale=0)
