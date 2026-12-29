"""Unit tests for TsiModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.tsi import TsiModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _trend(n: int, step: float) -> list[_Bar]:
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


def test_tsi_prefers_uptrend():
    model = TsiModel(tilt=1.0, min_tsi=0.0, scale=25.0)
    up = model.predict("AAPL", _Data(_trend(80, 0.01)).as_of, _Data(_trend(80, 0.01)))
    dn = model.predict("AAPL", _Data(_trend(80, -0.01)).as_of, _Data(_trend(80, -0.01)))
    assert up.value > dn.value
    assert dn.value == 0.0


def test_tsi_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        TsiModel(scale=0)
