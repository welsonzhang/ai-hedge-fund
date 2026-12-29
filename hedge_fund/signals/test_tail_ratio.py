"""Unit tests for TailRatioModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.tail_ratio import TailRatioModel, _tail_ratio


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


def test_tail_ratio_helper():
    rets = [0.01] * 50 + [0.04, -0.015, 0.02, -0.01]
    r = _tail_ratio(rets)
    assert r is not None
    assert r > 0


def test_tail_ratio_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(100):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.0 + 0.01 + (0.02 if i % 17 == 0 else (-0.008 if i % 11 == 0 else 0.0))
    model = TailRatioModel(tilt=1.0, min_ratio=0.5, scale=2.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "tail_ratio" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_tail_ratio_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        TailRatioModel(scale=0)
