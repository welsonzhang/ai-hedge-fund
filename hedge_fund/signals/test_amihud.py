"""Unit tests for AmihudModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.amihud import AmihudModel


class _Bar:
    def __init__(self, time: str, close: float, volume: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.01
        self.low = close * 0.99
        self.volume = volume


def _path_improve() -> list[_Bar]:
    """High amihud early, then liquid late → ratio < 1."""
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(50):
        px = px * (1.01 if i % 2 == 0 else 0.99)
        vol = 1e4 if i < 40 else 5e6
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, vol))
    return bars


def _path_worsen() -> list[_Bar]:
    """Liquid early, illiquid late → ratio > 1."""
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(50):
        px = px * (1.01 if i % 2 == 0 else 0.99)
        vol = 5e6 if i < 40 else 1e4
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, vol))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_amihud_prefers_improving_liquidity():
    improve = _path_improve()
    worsen = _path_worsen()
    model = AmihudModel(lookback_days=40, tilt=1.0, scale=0.5, max_ratio=1.0)
    a = model.predict("AAPL", _Data(improve).as_of, _Data(improve))
    b = model.predict("AAPL", _Data(worsen).as_of, _Data(worsen))
    assert a.value > b.value
    assert b.value == 0.0


def test_amihud_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        AmihudModel(scale=0)
