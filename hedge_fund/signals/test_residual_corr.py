"""Unit tests for ResidualCorrModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.residual_corr import ResidualCorrModel, _resid_ac1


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


def test_resid_ac1_helper():
    # alternating residual noise → negative AC1; stock outpaces bench on average
    stock = [100.0]
    bench = [100.0]
    for i in range(80):
        stock.append(stock[-1] * (1.012 if i % 2 == 0 else 1.008))
        bench.append(bench[-1] * 1.005)
    s_rets = [stock[i] / stock[i - 1] - 1 for i in range(1, len(stock))]
    b_rets = [bench[i] / bench[i - 1] - 1 for i in range(1, len(bench))]
    pair = _resid_ac1(s_rets, b_rets)
    assert pair is not None
    ac1, mean = pair
    assert mean > 0
    assert isinstance(ac1, float)


def test_residual_corr_emits():
    day0 = date(2024, 1, 1)
    stock, bench = [], []
    sp, bp = 100.0, 100.0
    for i in range(100):
        stock.append(_Bar((day0 + timedelta(days=i)).isoformat(), sp))
        bench.append(_Bar((day0 + timedelta(days=i)).isoformat(), bp))
        # mean-reverting residual + upward drift
        bump = 0.008 if i % 2 == 0 else -0.004
        sp *= 1.01 + bump
        bp *= 1.004
    model = ResidualCorrModel(tilt=1.0, max_ac1=0.5, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "resid_ac1" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_residual_corr_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ResidualCorrModel(scale=0)
