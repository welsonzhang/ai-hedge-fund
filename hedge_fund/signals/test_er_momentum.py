"""Unit tests for ErMomentumModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.er_momentum import ErMomentumModel, _er_mom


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


def test_er_mom_helper():
    closes = [100.0 * (1.01**i) for i in range(50)]
    score = _er_mom(closes, 40)
    assert score is not None
    assert score > 0


def test_er_momentum_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(80):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.012
    model = ErMomentumModel(tilt=1.0, min_score=0.0, scale=0.5)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "score" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_er_momentum_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ErMomentumModel(scale=0)
