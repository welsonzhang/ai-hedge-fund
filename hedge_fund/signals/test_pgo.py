"""Unit tests for PgoModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.pgo import PgoModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c * 1.01
        self.low = c * 0.99
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    px = 100.0
    bars = []
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_pgo_prefers_uptrend():
    model = PgoModel(tilt=1.0, min_pgo=0.0, scale=1.5)
    up = model.predict("AAPL", _Data(_series(40, 0.02)).as_of, _Data(_series(40, 0.02)))
    dn = model.predict("AAPL", _Data(_series(40, -0.02)).as_of, _Data(_series(40, -0.02)))
    assert up.value > dn.value
    assert dn.value == 0.0


def test_pgo_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        PgoModel(scale=0)
