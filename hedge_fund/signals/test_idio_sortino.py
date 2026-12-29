"""Unit tests for IdioSortinoModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.idio_sortino import IdioSortinoModel, _idio_sortino


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


class _Data:
    def __init__(self, stock: list[_Bar], bench: list[_Bar]) -> None:
        self._stock = stock
        self._bench = bench
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        src = self._bench if ticker == "SPY" else self._stock
        return [b for b in src if start <= b.time[:10] <= end]


def test_idio_sortino_helper():
    stock = [100.0 * (1.012**i) for i in range(80)]
    bench = [100.0 * (1.005**i) for i in range(80)]
    # add mild noise so downside exists
    stock = [c * (1.0 + (0.002 if i % 5 == 0 else -0.001)) for i, c in enumerate(stock)]
    score = _idio_sortino(stock, bench, 60)
    assert score is not None


def test_idio_sortino_emits():
    day0 = date(2024, 1, 1)
    stock, bench = [], []
    px_s, px_b = 100.0, 100.0
    for i in range(100):
        d = (day0 + timedelta(days=i)).isoformat()
        stock.append(_Bar(d, px_s))
        bench.append(_Bar(d, px_b))
        px_s *= 1.0 + 0.01 + (-0.002 if i % 7 == 0 else 0.001)
        px_b *= 1.0 + 0.004 + (-0.003 if i % 5 == 0 else 0.001)
    model = IdioSortinoModel(tilt=1.0, min_score=0.0, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "idio_sortino" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_idio_sortino_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        IdioSortinoModel(scale=0)
