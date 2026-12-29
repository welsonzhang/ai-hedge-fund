"""Unit tests for UpStreakModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.up_streak import UpStreakModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close
        self.low = close
        self.volume = 1_000_000


def _closes(values: list[float]) -> list[_Bar]:
    start = date(2024, 1, 1)
    return [_Bar((start + timedelta(days=i)).isoformat(), v) for i, v in enumerate(values)]


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_up_streak_prefers_longer_run():
    long = _closes([100, 101, 102, 103, 104, 105])
    short = _closes([100, 101, 100, 99, 98, 97])
    model = UpStreakModel(tilt=1.0, scale=5.0, min_streak=1)
    a = model.predict("AAPL", _Data(long).as_of, _Data(long))
    b = model.predict("AAPL", _Data(short).as_of, _Data(short))
    assert a.value > b.value
    assert b.value == 0.0
    assert a.metadata["streak"] == 5


def test_up_streak_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        UpStreakModel(scale=0)
