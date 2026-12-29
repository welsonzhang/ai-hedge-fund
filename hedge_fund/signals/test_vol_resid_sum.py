"""Unit tests for VolResidSumModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vol_resid_sum import VolResidSumModel


class _Bar:
    def __init__(self, time: str, c: float, v: float = 1_000_000.0) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = v


def _series(n: int, step: float, noise: float = 0.0, last_vol_mult: float = 1.0) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        vol = 1_000_000.0 * (last_vol_mult if i == n - 1 else 1.0)
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, vol))
        nudge = noise if (i % 2 == 0) else -noise * 0.5
        px *= 1.0 + step + nudge
    return bars


class _Data:
    def __init__(self, stock: list[_Bar], bench: list[_Bar]) -> None:
        self._stock = stock
        self._bench = bench
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        src = self._bench if ticker == "SPY" else self._stock
        return [b for b in src if start <= b.time[:10] <= end]


def test_vol_resid_sum_emits():
    stock = _series(80, 0.012, noise=0.02, last_vol_mult=1.5)
    bench = _series(80, 0.002, noise=0.005)
    model = VolResidSumModel(tilt=1.0, min_sum=-10.0, min_rel_vol=0.0, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "resid_sum" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_vol_resid_sum_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VolResidSumModel(scale=0)


def test_vol_resid_sum_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        VolResidSumModel(lookback_days=5)
