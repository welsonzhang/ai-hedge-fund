"""Unit tests for BetaBreakModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.beta_break import BetaBreakModel, _beta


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


def test_beta_helper():
    # stock = 0.5 * bench moves + drift → beta ~0.5
    s_rets = [0.5 * r + 0.01 for r in [0.02, -0.01, 0.03, -0.02, 0.01, 0.015, -0.005, 0.02]]
    b_rets = [0.02, -0.01, 0.03, -0.02, 0.01, 0.015, -0.005, 0.02]
    b = _beta(s_rets, b_rets)
    assert b is not None
    assert 0.3 < b < 0.7


def test_beta_break_emits():
    day0 = date(2024, 1, 1)
    stock, bench = [], []
    px_s, px_b = 100.0, 100.0
    for i in range(80):
        d = (day0 + timedelta(days=i)).isoformat()
        stock.append(_Bar(d, px_s))
        bench.append(_Bar(d, px_b))
        # mild stock drift; bench more volatile → low beta + positive ret
        px_s *= 1.0 + 0.008 + (0.001 if i % 3 == 0 else -0.0005)
        px_b *= 1.0 + (0.012 if i % 2 == 0 else -0.01)
    model = BetaBreakModel(tilt=1.0, max_beta=1.5, scale=1.0, min_bars=40)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "beta" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_beta_break_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        BetaBreakModel(scale=0)
