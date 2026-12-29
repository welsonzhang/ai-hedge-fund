"""Unit tests for BodyRatioModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.body_ratio import BodyRatioModel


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


def test_body_ratio_prefers_decisive_up_candles():
    strong = _bars([(100, 110, 99, 109)] * 5)  # large body up
    weak = _bars([(100, 110, 90, 100.5)] * 5)  # dojish
    model = BodyRatioModel(lookback_days=5, tilt=1.0, min_body=0.3)
    a = model.predict("AAPL", _Data(strong).as_of, _Data(strong))
    b = model.predict("AAPL", _Data(weak).as_of, _Data(weak))
    assert a.value > b.value


def test_body_ratio_rejects_bad_floor():
    with pytest.raises(ValueError, match="min_body"):
        BodyRatioModel(min_body=1.0)
