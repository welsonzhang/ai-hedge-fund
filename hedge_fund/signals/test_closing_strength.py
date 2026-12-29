"""Unit tests for ClosingStrengthModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.closing_strength import ClosingStrengthModel, _mean_clv


class _Bar:
    def __init__(self, time: str, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = c
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_mean_clv_helper():
    m = _mean_clv(
        highs=[10] * 20,
        lows=[8] * 20,
        closes=[9.8] * 20,
    )
    assert m is not None
    assert m > 0.5


def test_closing_strength_emits():
    day0 = date(2024, 1, 1)
    bars = [
        _Bar((day0 + timedelta(days=i)).isoformat(), 102, 98, 101.5)
        for i in range(50)
    ]
    model = ClosingStrengthModel(tilt=1.0, min_clv=0.0, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "mean_clv" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_closing_strength_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ClosingStrengthModel(scale=0)
