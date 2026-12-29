"""Unit tests for CoskewModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.coskew import CoskewModel, _coskew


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


def _crash_hedge_pair(n: int = 100) -> tuple[list[_Bar], list[_Bar]]:
    """Stock rises on average but falls less (or rises) when bench crashes."""
    day0 = date(2024, 1, 1)
    stock, bench = [], []
    sp, bp = 100.0, 100.0
    for i in range(n):
        stock.append(_Bar((day0 + timedelta(days=i)).isoformat(), sp))
        bench.append(_Bar((day0 + timedelta(days=i)).isoformat(), bp))
        phase = i % 7
        if phase == 0:
            # bench crash day; stock hedges (rises or mild drop)
            sp *= 1.002 + 0.001 * (i % 3)
            bp *= 0.97 - 0.005 * (i % 4)
        else:
            sp *= 1.008 + 0.001 * (i % 2)
            bp *= 1.004 + 0.0005 * (i % 3)
    return stock, bench


def test_coskew_helper_negative():
    stock_bars, bench_bars = _crash_hedge_pair(80)
    s = [b.close for b in stock_bars]
    b = [x.close for x in bench_bars]
    s_rets = [s[i] / s[i - 1] - 1 for i in range(1, len(s))]
    b_rets = [b[i] / b[i - 1] - 1 for i in range(1, len(b))]
    ck = _coskew(s_rets, b_rets)
    assert ck is not None
    assert ck < 0


def test_coskew_emits():
    stock, bench = _crash_hedge_pair(100)
    model = CoskewModel(tilt=1.0, max_coskew=0.5, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "coskew" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_coskew_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        CoskewModel(scale=0)
