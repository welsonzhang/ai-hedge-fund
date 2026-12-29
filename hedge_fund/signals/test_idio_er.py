"""Unit tests for IdioErModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.idio_er import IdioErModel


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
        nudge = noise if (i % 3 == 0) else -noise * 0.5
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


def test_idio_er_emits():
    stock = _series(90, 0.01, noise=0.002)
    bench = _series(90, 0.003, noise=0.001)
    model = IdioErModel(tilt=1.0, min_ratio=0.5, scale=1.0, require_positive_resid=False)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "ratio" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_idio_er_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        IdioErModel(scale=0)


def test_idio_er_rejects_short_window():
    with pytest.raises(ValueError, match="er_window"):
        IdioErModel(er_window=2)
