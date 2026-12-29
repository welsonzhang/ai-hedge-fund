"""Unit tests for UpGapHoldModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.up_gap_hold import UpGapHoldModel


class _Bar:
    def __init__(self, time: str, o: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = max(o, c)
        self.low = min(o, c)
        self.close = c
        self.volume = 1_000_000.0


def _gap_up_series(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        o = px * 1.01  # gap up
        c = o * 1.005  # holds
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, c))
        px = c
    return bars


class _Data:
    def __init__(self, stock: list[_Bar]) -> None:
        self._stock = stock
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._stock if start <= b.time[:10] <= end]


def test_up_gap_hold_emits():
    stock = _gap_up_series(60)
    model = UpGapHoldModel(tilt=1.0, min_hold=-1.0, scale=1.0, min_gaps=3)
    data = _Data(stock)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "mean_hold" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_up_gap_hold_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        UpGapHoldModel(scale=0)


def test_up_gap_hold_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        UpGapHoldModel(lookback_days=5)
