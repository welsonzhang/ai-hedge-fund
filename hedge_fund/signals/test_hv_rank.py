"""Unit tests for HvRankModel."""

from __future__ import annotations

from datetime import date, timedelta
from math import sin

import pytest

from hedge_fund.signals.hv_rank import HvRankModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.01
        self.low = close * 0.99
        self.volume = 1_000_000.0


def _calm_then(n: int) -> list[_Bar]:
    """Mostly flat path → low HV rank at the end."""
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        # tiny noise only
        px = 100.0 + 0.05 * sin(i / 3.0)
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
    return bars


def _wild(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        px = 100.0 + 15.0 * sin(i / 2.0)
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_hv_rank_prefers_calm():
    calm = _calm_then(120)
    wild = _wild(120)
    model = HvRankModel(vol_days=20, rank_days=60, tilt=1.0, max_rank=0.5, scale=0.5)
    a = model.predict("AAPL", _Data(calm).as_of, _Data(calm))
    b = model.predict("AAPL", _Data(wild).as_of, _Data(wild))
    assert a.value >= b.value


def test_hv_rank_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        HvRankModel(scale=0)
