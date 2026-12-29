"""Unit tests for CmfModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.cmf import CmfModel


class _Bar:
    def __init__(self, time: str, close: float, *, high: float, low: float, volume: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = high
        self.low = low
        self.volume = volume


def _path_accum() -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(30):
        d = (day0 + timedelta(days=i)).isoformat()
        # close near high → positive CLV
        bars.append(_Bar(d, 109.0, high=110.0, low=100.0, volume=1e6))
    return bars


def _path_distrib() -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(30):
        d = (day0 + timedelta(days=i)).isoformat()
        bars.append(_Bar(d, 101.0, high=110.0, low=100.0, volume=1e6))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_cmf_prefers_accumulation():
    model = CmfModel(lookback_days=20, tilt=1.0, scale=0.20, min_cmf=0.0)
    a = model.predict("AAPL", _Data(_path_accum()).as_of, _Data(_path_accum()))
    b = model.predict("AAPL", _Data(_path_distrib()).as_of, _Data(_path_distrib()))
    assert a.value > b.value
    assert b.value == 0.0


def test_cmf_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        CmfModel(scale=0)
