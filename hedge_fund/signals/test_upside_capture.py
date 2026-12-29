"""Unit tests for UpsideCaptureModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.upside_capture import UpsideCaptureModel, _upside_capture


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


def test_upside_capture_helper():
    # stock amplifies bench ups
    b = [0.01, -0.01, 0.02, -0.005, 0.015, -0.01, 0.01, 0.02, -0.008, 0.012]
    s = [1.5 * x if x > 0 else 0.5 * x for x in b]
    cap = _upside_capture(s, b)
    assert cap is not None
    assert cap > 1.0


def test_upside_capture_emits():
    day0 = date(2024, 1, 1)
    stock, bench = [], []
    px_s, px_b = 100.0, 100.0
    for i in range(100):
        d = (day0 + timedelta(days=i)).isoformat()
        stock.append(_Bar(d, px_s))
        bench.append(_Bar(d, px_b))
        b_ret = 0.01 if i % 2 == 0 else -0.005
        px_b *= 1.0 + b_ret
        px_s *= 1.0 + (1.6 * b_ret if b_ret > 0 else 0.3 * b_ret)
    model = UpsideCaptureModel(tilt=1.0, min_capture=0.5, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "upside_capture" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_upside_capture_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        UpsideCaptureModel(scale=0)
