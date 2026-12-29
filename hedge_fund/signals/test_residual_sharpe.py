"""Unit tests for ResidualSharpeModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.residual_sharpe import ResidualSharpeModel, _residual_ir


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


def test_residual_ir_helper():
    stock = [100.0 * (1.015**i) for i in range(80)]
    bench = [100.0 * (1.005**i) for i in range(80)]
    ir = _residual_ir(stock, bench, 60)
    assert ir is not None
    assert ir > 0


def test_residual_sharpe_emits():
    # stock outpaces bench; *different* noise so resid vol > 0
    stock = _series(100, 0.012, noise=0.002)
    bench = _series(100, 0.004, noise=0.0005)
    model = ResidualSharpeModel(tilt=1.0, min_ir=0.0, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "resid_ir" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_residual_sharpe_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ResidualSharpeModel(scale=0)
