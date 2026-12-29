"""Unit tests for DownsideBetaModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.downside_beta import DownsideBetaModel, _downside_beta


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


def _defensive_pair(n: int = 100) -> tuple[list[_Bar], list[_Bar]]:
    """Stock drops less than SPY on down days; varies magnitudes so var_b > 0."""
    day0 = date(2024, 1, 1)
    stock, bench = [], []
    sp, bp = 100.0, 100.0
    for i in range(n):
        stock.append(_Bar((day0 + timedelta(days=i)).isoformat(), sp))
        bench.append(_Bar((day0 + timedelta(days=i)).isoformat(), bp))
        # Mix down-day sizes so bench downside variance is nonzero
        phase = i % 5
        if phase == 0:
            sp *= 0.998 - 0.0005 * (i % 3)
            bp *= 0.985 - 0.004 * (i % 4)
        elif phase == 1:
            sp *= 0.999
            bp *= 0.992 - 0.002 * (i % 3)
        else:
            sp *= 1.010 + 0.001 * (i % 3)
            bp *= 1.004 + 0.0005 * (i % 2)
    return stock, bench


def test_downside_beta_helper():
    stock_bars, bench_bars = _defensive_pair(80)
    stock = [b.close for b in stock_bars]
    bench = [b.close for b in bench_bars]
    s_rets = [stock[i] / stock[i - 1] - 1 for i in range(1, len(stock))]
    b_rets = [bench[i] / bench[i - 1] - 1 for i in range(1, len(bench))]
    beta = _downside_beta(s_rets, b_rets)
    assert beta is not None
    assert beta < 1.0


def test_downside_beta_emits():
    stock, bench = _defensive_pair(100)
    model = DownsideBetaModel(tilt=1.0, max_beta=1.2, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "downside_beta" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_downside_beta_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        DownsideBetaModel(scale=0)
