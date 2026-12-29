"""Unit tests for ResidPersistenceModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.resid_persistence import ResidPersistenceModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float, noise: float = 0.0) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        # positively autocorrelated noise via AR-ish nudge
        nudge = noise if (i % 4 in (0, 1)) else -noise * 0.3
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


def test_resid_persistence_emits():
    stock = _series(120, 0.008, noise=0.003)
    bench = _series(120, 0.002, noise=0.001)
    model = ResidPersistenceModel(tilt=1.0, min_acf=-1.0, scale=1.0, require_positive_mean=False)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "acf" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_resid_persistence_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ResidPersistenceModel(scale=0)


def test_resid_persistence_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        ResidPersistenceModel(lookback_days=10)
