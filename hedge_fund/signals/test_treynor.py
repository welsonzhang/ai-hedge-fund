"""Unit tests for TreynorModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.treynor import TreynorModel, _beta_and_excess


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
        bump = noise if i % 2 == 0 else -noise
        px *= 1.0 + step + bump
    return bars


class _Data:
    def __init__(self, stock: list[_Bar], bench: list[_Bar]) -> None:
        self._stock = stock
        self._bench = bench
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        src = self._bench if ticker == "SPY" else self._stock
        return [b for b in src if start <= b.time[:10] <= end]


def test_beta_and_excess_helper():
    stock = [100.0 * (1.015**i) for i in range(80)]
    bench = [100.0 * (1.005**i) for i in range(80)]
    # add alternating noise so cov/var defined
    stock = [s * (1.0 + (0.002 if i % 2 == 0 else -0.002)) for i, s in enumerate(stock)]
    bench = [b * (1.0 + (0.001 if i % 2 == 0 else -0.001)) for i, b in enumerate(bench)]
    s_rets = [stock[i] / stock[i - 1] - 1 for i in range(1, len(stock))]
    b_rets = [bench[i] / bench[i - 1] - 1 for i in range(1, len(bench))]
    pair = _beta_and_excess(s_rets, b_rets)
    assert pair is not None
    beta, excess = pair
    assert beta > 0
    assert excess > 0


def test_treynor_emits():
    stock = _series(100, 0.012, noise=0.003)
    bench = _series(100, 0.004, noise=0.002)
    model = TreynorModel(tilt=1.0, min_treynor=0.0, scale=1.0, min_beta=0.05)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "treynor" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_treynor_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        TreynorModel(scale=0)
