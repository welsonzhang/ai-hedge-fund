"""Unit tests for RainbowModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.rainbow import RainbowModel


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


def test_rainbow_aligns_in_uptrend():
    model = RainbowModel(tilt=1.0, min_spread=0.0, scale=0.02)
    up = model.predict("AAPL", _Data(_series(80, 0.02)).as_of, _Data(_series(80, 0.02)))
    dn = model.predict("AAPL", _Data(_series(80, -0.02)).as_of, _Data(_series(80, -0.02)))
    assert up.metadata["aligned"] is True
    assert up.value > dn.value
    assert up.metadata["avg_spread"] > dn.metadata["avg_spread"]


def test_rainbow_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        RainbowModel(scale=0)
