"""Unit tests for BetaResidSumModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.beta_resid_sum import BetaResidSumModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float, noise: float = 0.0, beta_scale: float = 1.0) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        # Later half less market-tied → falling beta with idiosyncratic drift.
        scale = beta_scale * (0.4 if i > n // 2 else 1.0)
        nudge = noise if (i % 2 == 0) else -noise * 0.5
        px *= 1.0 + step * scale + nudge
    return bars


class _Data:
    def __init__(self, stock: list[_Bar], bench: list[_Bar]) -> None:
        self._stock = stock
        self._bench = bench
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        src = self._bench if ticker == "SPY" else self._stock
        return [b for b in src if start <= b.time[:10] <= end]


def test_beta_resid_sum_emits():
    stock = _series(120, 0.01, noise=0.02, beta_scale=1.0)
    bench = _series(120, 0.003, noise=0.005, beta_scale=1.0)
    model = BetaResidSumModel(tilt=1.0, min_sum=-10.0, max_beta_ratio=99.0, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "resid_sum" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_beta_resid_sum_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        BetaResidSumModel(scale=0)


def test_beta_resid_sum_rejects_bad_windows():
    with pytest.raises(ValueError, match="short_days"):
        BetaResidSumModel(short_days=5, long_days=10)
