"""Unit tests for ResidualVolModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.residual_vol import ResidualVolModel, _residual_vol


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
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, stock: list[_Bar], bench: list[_Bar]) -> None:
        self._stock = stock
        self._bench = bench
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        src = self._bench if ticker == "SPY" else self._stock
        return [b for b in src if start <= b.time[:10] <= end]


def test_residual_vol_helper():
    stock = [100.0 * (1.012**i) for i in range(80)]
    bench = [100.0 * (1.008**i) for i in range(80)]
    out = _residual_vol(stock, bench, 60)
    assert out is not None
    vol, mean = out
    assert vol >= 0
    assert mean > 0


def test_residual_vol_emits():
    stock = _series(100, 0.012)
    bench = _series(100, 0.008)
    model = ResidualVolModel(tilt=1.0, max_vol=0.05, scale=0.05)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "resid_vol" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_residual_vol_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ResidualVolModel(scale=0)
