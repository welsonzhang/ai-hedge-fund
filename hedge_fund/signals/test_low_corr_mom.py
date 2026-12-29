"""Unit tests for LowCorrMomModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.low_corr_mom import LowCorrMomModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float, noise: float = 0.0, phase: int = 0) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        nudge = noise if ((i + phase) % 3 == 0) else -noise * 0.7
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


def test_low_corr_mom_emits():
    # decorrelated noise phases
    stock = _series(100, 0.01, noise=0.008, phase=0)
    bench = _series(100, 0.002, noise=0.006, phase=1)
    model = LowCorrMomModel(tilt=1.0, min_ret=0.0, max_corr=0.95, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "corr" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_low_corr_mom_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        LowCorrMomModel(scale=0)


def test_low_corr_mom_rejects_short_corr_window():
    with pytest.raises(ValueError, match="corr_window"):
        LowCorrMomModel(corr_window=5)
