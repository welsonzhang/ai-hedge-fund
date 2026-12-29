"""Unit tests for VolRocModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vol_roc import VolRocModel


class _Bar:
    def __init__(self, time: str, c: float, v: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = v


def _series(n: int, c_step: float, v_step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px, vol = 100.0, 1_000_000.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, vol))
        px *= 1.0 + c_step
        vol *= 1.0 + v_step
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_vol_roc_prefers_rising_vol_and_price():
    model = VolRocModel(tilt=1.0, min_vroc=-1.0, scale=2.0)
    up = model.predict("AAPL", _Data(_series(40, 0.01, 0.05)).as_of, _Data(_series(40, 0.01, 0.05)))
    dn = model.predict("AAPL", _Data(_series(40, -0.01, -0.05)).as_of, _Data(_series(40, -0.01, -0.05)))
    assert up.metadata["vroc"] > dn.metadata["vroc"]
    assert up.value > dn.value


def test_vol_roc_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VolRocModel(scale=0)
