"""Unit tests for VwMomentumModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vw_momentum import VwMomentumModel


class _Bar:
    def __init__(self, time: str, c: float, v: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = v


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_vw_momentum_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(60):
        px *= 1.01
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, 1_000_000.0 + i * 10_000))
    model = VwMomentumModel(tilt=1.0, min_mom=0.0, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "vw_mom" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_vw_momentum_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VwMomentumModel(scale=0)


def test_vw_momentum_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        VwMomentumModel(lookback_days=2)
