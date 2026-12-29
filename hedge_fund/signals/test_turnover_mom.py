"""Unit tests for TurnoverMomModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.turnover_mom import TurnoverMomModel


class _Bar:
    def __init__(self, time: str, c: float, v: float = 1_000_000.0) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = v


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        # alternate high/low turnover; up days get high volume
        vol = 2_000_000.0 if step > 0 else 500_000.0
        if i % 3 == 0:
            vol *= 1.5
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, vol))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, stock: list[_Bar]) -> None:
        self._stock = stock
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._stock if start <= b.time[:10] <= end]


def test_turnover_mom_emits():
    stock = _series(80, 0.008)
    model = TurnoverMomModel(tilt=1.0, min_sum=-1.0, scale=1.0)
    data = _Data(stock)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "hi_sum" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_turnover_mom_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        TurnoverMomModel(scale=0)


def test_turnover_mom_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        TurnoverMomModel(lookback_days=5)
