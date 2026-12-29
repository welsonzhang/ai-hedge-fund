"""Unit tests for MomAtrModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.mom_atr import MomAtrModel, _atr_pct


class _Bar:
    def __init__(self, time: str, c: float, rng: float = 1.0) -> None:
        self.time = time
        self.open = c
        self.high = c + rng
        self.low = c - rng
        self.close = c
        self.volume = 1_000_000.0


class _Data:
    def __init__(self, stock: list[_Bar]) -> None:
        self._stock = stock
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._stock if start <= b.time[:10] <= end]


def test_atr_pct_helper():
    highs = [101 + i for i in range(30)]
    lows = [99 + i for i in range(30)]
    closes = [100.0 + i for i in range(30)]
    atrp = _atr_pct(highs, lows, closes, 14)
    assert atrp is not None
    assert atrp > 0


def test_mom_atr_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(80):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, rng=0.5))
        px *= 1.015
    model = MomAtrModel(tilt=1.0, min_score=0.0, scale=5.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "score" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_mom_atr_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        MomAtrModel(scale=0)
