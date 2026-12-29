"""Unit tests for ChaikinOscModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.chaikin_osc import ChaikinOscModel


class _Bar:
    def __init__(self, time: str, close: float, *, high: float | None = None, low: float | None = None, vol: float = 1e6) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.01 if high is None else high
        self.low = close * 0.99 if low is None else low
        self.volume = vol


def _path(n: int, start_px: float, end_px: float, *, close_near: str = "mid") -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(n):
        t = i / max(1, n - 1)
        px = start_px + (end_px - start_px) * t
        if close_near == "low":
            bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, high=px * 1.02, low=px * 0.99))
        else:
            bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, high=px * 1.01, low=px * 0.98))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_chaikin_osc_prefers_weak_closes():
    weak = _path(40, 120.0, 90.0, close_near="low")
    strong = _path(40, 90.0, 120.0, close_near="mid")
    model = ChaikinOscModel(tilt=1.0, max_osc=0.05, scale=0.5)
    a = model.predict("AAPL", _Data(weak).as_of, _Data(weak))
    b = model.predict("AAPL", _Data(strong).as_of, _Data(strong))
    assert a.value >= b.value


def test_chaikin_osc_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ChaikinOscModel(scale=0)
