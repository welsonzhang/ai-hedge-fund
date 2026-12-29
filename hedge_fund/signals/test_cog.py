"""Unit tests for CogModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.cog import CogModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _crash_end(n: int = 30) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 0.97 if i >= n - 5 else 1.002
    return bars


def _rally_end(n: int = 30) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.03 if i >= n - 5 else 1.002
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_cog_prefers_recent_crash():
    model = CogModel(tilt=1.0, max_cg=-5.0, scale=0.5)
    a = model.predict("AAPL", _Data(_crash_end()).as_of, _Data(_crash_end()))
    b = model.predict("AAPL", _Data(_rally_end()).as_of, _Data(_rally_end()))
    assert a.metadata["cg"] < b.metadata["cg"]  # more negative = washout
    assert a.value > b.value


def test_cog_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        CogModel(scale=0)
