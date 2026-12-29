"""Unit tests for ResidualSkewModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.residual_skew import ResidualSkewModel, _residual_skew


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


def test_residual_skew_helper():
    stock = [100.0]
    bench = [100.0]
    px_s, px_b = 100.0, 100.0
    for i in range(70):
        # mostly small ups; occasional big residual up → positive skew
        bump = 0.03 if i % 11 == 0 else 0.008
        px_s *= 1.0 + bump
        px_b *= 1.005
        stock.append(px_s)
        bench.append(px_b)
    out = _residual_skew(stock, bench, 60)
    assert out is not None
    skew, mean = out
    assert mean > 0


def test_residual_skew_emits():
    day0 = date(2024, 1, 1)
    stock, bench = [], []
    px_s, px_b = 100.0, 100.0
    for i in range(100):
        d = (day0 + timedelta(days=i)).isoformat()
        stock.append(_Bar(d, px_s))
        bench.append(_Bar(d, px_b))
        bump = 0.025 if i % 9 == 0 else 0.006
        px_s *= 1.0 + bump + (-0.002 if i % 5 == 0 else 0.0)
        px_b *= 1.0 + 0.004 + (-0.003 if i % 4 == 0 else 0.001)
    model = ResidualSkewModel(tilt=1.0, min_skew=-1.0, scale=2.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "resid_skew" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_residual_skew_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ResidualSkewModel(scale=0)
