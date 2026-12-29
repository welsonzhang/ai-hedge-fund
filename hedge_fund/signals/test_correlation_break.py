"""Unit tests for CorrelationBreakModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.correlation_break import CorrelationBreakModel, _corr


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


def test_corr_helper():
    a = [0.01 * ((-1) ** i) for i in range(40)]
    b = [0.02 * ((-1) ** i) for i in range(40)]
    c = _corr(a, b)
    assert c is not None
    assert abs(c - 1.0) < 1e-9


def test_correlation_break_emits():
    # noisy up stock vs weakly related bench (nonzero variances)
    day0 = date(2024, 1, 1)
    stock = []
    bench = []
    px_s, px_b = 100.0, 100.0
    for i in range(80):
        d = (day0 + timedelta(days=i)).isoformat()
        stock.append(_Bar(d, px_s))
        bench.append(_Bar(d, px_b))
        px_s *= 1.0 + 0.01 + (0.004 if i % 3 == 0 else -0.002)
        px_b *= 1.0 + (0.006 if i % 2 == 0 else -0.003)
    model = CorrelationBreakModel(tilt=1.0, max_corr=0.95, scale=1.0, min_bars=40)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "corr" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_correlation_break_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        CorrelationBreakModel(scale=0)
