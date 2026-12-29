"""Unit tests for AdaptiveMomModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.adaptive_mom import AdaptiveMomModel, _er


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


def test_er_helper():
    closes = [100.0 * (1.01**i) for i in range(40)]
    er = _er(closes, 20)
    assert er is not None
    assert er > 0.9


def test_adaptive_mom_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(120):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.01
    model = AdaptiveMomModel(tilt=1.0, min_ret=0.0, scale=0.5)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "er" in sig.metadata and "lookback" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_adaptive_mom_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        AdaptiveMomModel(scale=0)
