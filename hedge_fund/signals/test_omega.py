"""Unit tests for OmegaModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.omega import OmegaModel, _omega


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


def test_omega_helper():
    rets = [0.02, -0.005, 0.015, -0.004, 0.01, -0.003, 0.012, 0.008, -0.002, 0.01]
    om = _omega(rets)
    assert om is not None
    assert om > 1.0


def test_omega_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(80):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.0 + 0.012 + (-0.003 if i % 4 == 0 else 0.0)
    model = OmegaModel(tilt=1.0, min_omega=0.5, scale=2.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "omega" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_omega_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        OmegaModel(scale=0)
