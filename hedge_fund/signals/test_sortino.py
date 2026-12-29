"""Unit tests for SortinoModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.sortino import SortinoModel, _sortino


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


def test_sortino_helper():
    rets = [0.01, -0.005, 0.012, -0.003, 0.008, -0.004, 0.01, 0.006, -0.002, 0.009]
    s = _sortino(rets)
    assert s is not None
    assert s > 0


def test_sortino_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(100):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.0 + 0.01 + (-0.003 if i % 5 == 0 else 0.0)
    model = SortinoModel(tilt=1.0, min_sortino=0.0, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "sortino" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_sortino_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        SortinoModel(scale=0)
