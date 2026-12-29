"""Unit tests for IntradayMomModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.intraday_mom import IntradayMomModel


class _Bar:
    def __init__(self, time: str, o: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = max(o, c) * 1.01
        self.low = min(o, c) * 0.99
        self.close = c
        self.volume = 1_000_000.0


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_intraday_mom_emits():
    day0 = date(2024, 1, 1)
    bars = [
        _Bar((day0 + timedelta(days=i)).isoformat(), 100.0, 101.5)
        for i in range(50)
    ]
    model = IntradayMomModel(tilt=1.0, min_mom=0.0, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "intraday_mom" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_intraday_mom_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        IntradayMomModel(scale=0)


def test_intraday_mom_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        IntradayMomModel(lookback_days=2)
