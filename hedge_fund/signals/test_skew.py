"""Unit tests for SkewModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.skew import SkewModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _series_with_jumps(n: int, *, upside: bool) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        if i == n // 2:
            px *= 1.08 if upside else 0.92
        else:
            px *= 1.001
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_skew_prefers_upside_jumps():
    model = SkewModel(tilt=1.0, min_skew=-2.0, scale=2.0)
    up = model.predict("AAPL", _Data(_series_with_jumps(40, upside=True)).as_of, _Data(_series_with_jumps(40, upside=True)))
    dn = model.predict("AAPL", _Data(_series_with_jumps(40, upside=False)).as_of, _Data(_series_with_jumps(40, upside=False)))
    assert up.metadata["skew"] > dn.metadata["skew"]
    assert up.value >= dn.value


def test_skew_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        SkewModel(scale=0)
