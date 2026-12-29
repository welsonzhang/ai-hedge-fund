"""Unit tests for ResidualAccelModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.residual_accel import ResidualAccelModel, _resid_accel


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


def _accel_pair(n: int = 100) -> tuple[list[_Bar], list[_Bar]]:
    """Stock accelerates vs bench in the second half."""
    day0 = date(2024, 1, 1)
    stock, bench = [], []
    sp, bp = 100.0, 100.0
    for i in range(n):
        stock.append(_Bar((day0 + timedelta(days=i)).isoformat(), sp))
        bench.append(_Bar((day0 + timedelta(days=i)).isoformat(), bp))
        if i < n // 2:
            sp *= 1.004
            bp *= 1.005
        else:
            sp *= 1.015
            bp *= 1.004
    return stock, bench


def test_resid_accel_helper():
    stock_bars, bench_bars = _accel_pair(80)
    s = [b.close for b in stock_bars]
    b = [x.close for x in bench_bars]
    s_rets = [s[i] / s[i - 1] - 1 for i in range(1, len(s))]
    b_rets = [b[i] / b[i - 1] - 1 for i in range(1, len(b))]
    pair = _resid_accel(s_rets, b_rets)
    assert pair is not None
    accel, recent = pair
    assert accel > 0
    assert recent > 0


def test_residual_accel_emits():
    stock, bench = _accel_pair(100)
    model = ResidualAccelModel(tilt=1.0, min_accel=0.0, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "resid_accel" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_residual_accel_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ResidualAccelModel(scale=0)
