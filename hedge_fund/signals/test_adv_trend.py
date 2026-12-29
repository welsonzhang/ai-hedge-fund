"""Unit tests for AdvTrendModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.adv_trend import AdvTrendModel


class _Bar:
    def __init__(self, time: str, c: float, v: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = v


class _Data:
    def __init__(self, stock: list[_Bar]) -> None:
        self._stock = stock
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._stock if start <= b.time[:10] <= end]


def test_adv_trend_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(80):
        # rising volume into recent window + up price
        vol = 1_000_000.0 * (1.0 + 0.02 * i)
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, vol))
        px *= 1.01
    model = AdvTrendModel(tilt=1.0, min_ratio=0.5, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "adv_ratio" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_adv_trend_flat_volume_zero_hard():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(80):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, 1_000_000.0))
        px *= 1.01
    model = AdvTrendModel(tilt=1.0, min_ratio=1.05, scale=0.3)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert sig.value == 0.0


def test_adv_trend_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        AdvTrendModel(scale=0)
