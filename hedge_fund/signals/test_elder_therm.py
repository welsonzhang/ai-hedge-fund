"""Unit tests for ElderThermModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.elder_therm import ElderThermModel, _therm


class _Bar:
    def __init__(self, time: str, c: float, wide: bool = False) -> None:
        self.time = time
        self.open = c
        span = 0.05 if wide else 0.01
        self.high = c * (1 + span)
        self.low = c * (1 - span)
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        # last few bars cooler
        wide = i < n - 5
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, wide=wide))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_therm_helper_cool():
    bars = _series(60, 0.005)
    highs = [b.high for b in bars]
    lows = [b.low for b in bars]
    closes = [b.close for b in bars]
    cool = _therm(highs, lows, closes, 22)
    assert cool is not None


def test_elder_therm_emits():
    model = ElderThermModel(tilt=1.0, min_cool=-1.0, scale=1.0)
    data = _Data(_series(60, 0.005))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "cool" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_elder_therm_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ElderThermModel(scale=0)
