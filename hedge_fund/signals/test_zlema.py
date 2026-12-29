"""Unit tests for ZlemaModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.zlema import ZlemaModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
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


def test_zlema_prefers_uptrend():
    model = ZlemaModel(tilt=1.0, min_dist=0.0, scale=0.04)
    up = model.predict("AAPL", _Data(_series(50, 0.02)).as_of, _Data(_series(50, 0.02)))
    dn = model.predict("AAPL", _Data(_series(50, -0.02)).as_of, _Data(_series(50, -0.02)))
    assert up.value > dn.value
    assert up.metadata["dist"] > dn.metadata["dist"]



def test_zlema_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ZlemaModel(scale=0)
