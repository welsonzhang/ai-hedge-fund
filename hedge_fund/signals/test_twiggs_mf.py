"""Unit tests for TwiggsMfModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.twiggs_mf import TwiggsMfModel


class _Bar:
    def __init__(self, time: str, c: float, *, close_high: bool) -> None:
        self.time = time
        self.open = c
        self.high = c * 1.02
        self.low = c * 0.98
        self.close = c * 1.015 if close_high else c * 0.985
        self.volume = 1_000_000.0


def _series(n: int, close_high: bool) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, close_high=close_high))
        px *= 1.01
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_twiggs_prefers_accumulation():
    model = TwiggsMfModel(tilt=1.0, min_tmf=-1.0, scale=1.0)
    acc = model.predict("AAPL", _Data(_series(50, True)).as_of, _Data(_series(50, True)))
    dist = model.predict("AAPL", _Data(_series(50, False)).as_of, _Data(_series(50, False)))
    assert acc.metadata["tmf"] > dist.metadata["tmf"]
    assert acc.value >= dist.value


def test_twiggs_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        TwiggsMfModel(scale=0)
