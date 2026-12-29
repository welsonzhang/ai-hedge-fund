"""Unit tests for DollarThrustModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.dollar_thrust import DollarThrustModel


class _Bar:
    def __init__(self, time: str, c: float, v: float = 1_000_000.0) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = v


def _series(n: int, step: float, noise: float = 0.0) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, 1_000_000.0 + 10_000 * i))
        nudge = noise if (i % 2 == 0) else -noise * 0.5
        px *= 1.0 + step + nudge
    return bars


class _Data:
    def __init__(self, stock: list[_Bar]) -> None:
        self._stock = stock
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._stock if start <= b.time[:10] <= end]


def test_dollar_thrust_emits():
    stock = _series(60, 0.01, noise=0.005)
    model = DollarThrustModel(tilt=1.0, min_thrust=0.0, scale=1.0)
    data = _Data(stock)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "thrust" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_dollar_thrust_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        DollarThrustModel(scale=0)


def test_dollar_thrust_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        DollarThrustModel(lookback_days=2)
