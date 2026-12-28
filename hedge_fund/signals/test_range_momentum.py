"""Unit tests for RangeMomentumModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.range_momentum import RangeMomentumModel


class _Bar:
    def __init__(self, time: str, *, high: float, low: float) -> None:
        self.time = time
        mid = (high + low) / 2.0
        self.open = mid
        self.close = mid
        self.high = high
        self.low = low
        self.volume = 1_000_000


def _ranges(specs: list[tuple[float, float]]) -> list[_Bar]:
    start = date(2024, 1, 1)
    return [
        _Bar((start + timedelta(days=i)).isoformat(), high=h, low=l)
        for i, (h, l) in enumerate(specs)
    ]


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_range_momentum_prefers_expanding_ranges():
    expand = _ranges([(101, 99)] * 20 + [(110, 90)] * 20)
    shrink = _ranges([(110, 90)] * 20 + [(101, 99)] * 20)
    model = RangeMomentumModel(lookback_days=40, tilt=1.0, scale=0.5)
    a = model.predict("AAPL", _Data(expand).as_of, _Data(expand))
    b = model.predict("AAPL", _Data(shrink).as_of, _Data(shrink))
    assert a.value > b.value
    assert b.value == 0.0


def test_range_momentum_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        RangeMomentumModel(scale=0)
