"""Unit tests for ClosePercentileModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.close_percentile import ClosePercentileModel


class _Bar:
    def __init__(self, time: str, *, high: float, low: float, close: float) -> None:
        self.time = time
        self.open = close
        self.high = high
        self.low = low
        self.close = close
        self.volume = 1_000_000


def _range_bars(n: int, *, last_close: float) -> list[_Bar]:
    start = date(2024, 1, 1)
    bars = [
        _Bar((start + timedelta(days=i)).isoformat(), high=110.0, low=90.0, close=100.0)
        for i in range(n - 1)
    ]
    bars.append(
        _Bar((start + timedelta(days=n - 1)).isoformat(), high=110.0, low=90.0, close=last_close)
    )
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_close_percentile_prefers_near_high():
    hi = _range_bars(60, last_close=108.0)
    lo = _range_bars(60, last_close=92.0)
    model = ClosePercentileModel(lookback_days=55, tilt=1.0, min_percentile=0.5)
    a = model.predict("AAPL", _Data(hi).as_of, _Data(hi))
    b = model.predict("AAPL", _Data(lo).as_of, _Data(lo))
    assert a.value > b.value
    assert b.value == 0.0


def test_close_percentile_rejects_bad_floor():
    with pytest.raises(ValueError, match="min_percentile"):
        ClosePercentileModel(min_percentile=1.0)
