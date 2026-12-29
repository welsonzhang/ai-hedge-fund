"""Unit tests for TrendR2Model."""

from __future__ import annotations

from datetime import date, timedelta
from math import exp

import pytest

from hedge_fund.signals.trend_r2 import TrendR2Model, _trend_r2


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


class _Data:
    def __init__(self, stock: list[_Bar]) -> None:
        self._stock = stock
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._stock if start <= b.time[:10] <= end]


def test_trend_r2_helper():
    closes = [100.0 * exp(0.01 * i) for i in range(50)]
    out = _trend_r2(closes, 40)
    assert out is not None
    r2, slope = out
    assert r2 > 0.95
    assert slope > 0


def test_trend_r2_emits():
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(80):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), 100.0 * exp(0.008 * i)))
    model = TrendR2Model(tilt=1.0, min_r2=0.3, scale=0.5)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "r2" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_trend_r2_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        TrendR2Model(scale=0)
