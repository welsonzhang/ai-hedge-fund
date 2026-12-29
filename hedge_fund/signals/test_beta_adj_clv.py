"""Unit tests for BetaAdjClvModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.beta_adj_clv import BetaAdjClvModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float, noise: float = 0.0) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        h, l = px + 1.5, px - 1.5
        c = px + 1.2  # high CLV
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, h, l, c))
        nudge = noise if (i % 3 == 0) else -noise * 0.4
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


def test_beta_adj_clv_emits():
    stock = _series(80, 0.004, noise=0.002)
    bench = _series(80, 0.003, noise=0.002)
    model = BetaAdjClvModel(tilt=1.0, min_clv=0.0, max_beta=5.0, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "clv" in sig.metadata and "beta" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_beta_adj_clv_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        BetaAdjClvModel(scale=0)


def test_beta_adj_clv_rejects_short_lookback():
    with pytest.raises(ValueError, match="beta_lookback"):
        BetaAdjClvModel(beta_lookback=5)
