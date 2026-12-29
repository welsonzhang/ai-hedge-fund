"""Unit tests for VolScaledMomModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vol_scaled_mom import VolScaledMomModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.0 + step + (0.002 if i % 2 == 0 else -0.001)
    return bars


class _Data:
    def __init__(self, stock: list[_Bar]) -> None:
        self._stock = stock
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._stock if start <= b.time[:10] <= end]


def test_vol_scaled_mom_emits():
    stock = _series(90, 0.006)
    model = VolScaledMomModel(tilt=1.0, min_ir=-10.0, scale=1.0)
    data = _Data(stock)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "ir" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_vol_scaled_mom_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VolScaledMomModel(scale=0)


def test_vol_scaled_mom_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        VolScaledMomModel(lookback_days=5)
