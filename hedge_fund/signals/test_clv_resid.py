"""Unit tests for ClvResidModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.clv_resid import ClvResidModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float, noise: float = 0.0, high_clv: bool = True) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        is_last = i == n - 1
        if is_last and high_clv:
            o, h, l, c = px, px + 2, px - 0.5, px + 1.8
        else:
            o, h, l, c = px, px + 1, px - 1, px + 0.2
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, h, l, c))
        nudge = noise if (i % 2 == 0) else -noise * 0.5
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


def test_clv_resid_emits():
    stock = _series(80, 0.012, noise=0.004, high_clv=True)
    bench = _series(80, 0.002, noise=0.001, high_clv=False)
    model = ClvResidModel(tilt=1.0, min_clv=0.0, min_resid=-1.0, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "clv" in sig.metadata and "mean_r" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_clv_resid_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ClvResidModel(scale=0)


def test_clv_resid_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        ClvResidModel(lookback_days=2)
