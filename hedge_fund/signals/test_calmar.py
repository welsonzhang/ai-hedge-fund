"""Unit tests for CalmarModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.calmar import CalmarModel, _calmar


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


def test_calmar_helper():
    closes = [100.0 * (1.01**i) for i in range(60)]
    # mild dip mid-window
    closes[30] *= 0.97
    score = _calmar(closes, 50)
    assert score is not None
    assert score > 0


def test_calmar_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(100):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.012 if i % 10 != 5 else 0.98
    model = CalmarModel(tilt=1.0, min_calmar=0.0, scale=5.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "calmar" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_calmar_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        CalmarModel(scale=0)
