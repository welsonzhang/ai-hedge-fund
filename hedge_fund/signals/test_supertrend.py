"""Unit tests for SupertrendModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.supertrend import SupertrendModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.01
        self.low = close * 0.99
        self.volume = 1_000_000.0


def _path(n: int, start_px: float, end_px: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(n):
        t = i / max(1, n - 1)
        px = start_px + (end_px - start_px) * t
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_supertrend_prefers_uptrend():
    up = _path(60, 80.0, 140.0)
    down = _path(60, 140.0, 80.0)
    model = SupertrendModel(lookback_days=10, atr_mult=3.0, tilt=1.0, scale=0.1)
    a = model.predict("AAPL", _Data(up).as_of, _Data(up))
    b = model.predict("AAPL", _Data(down).as_of, _Data(down))
    assert a.value > b.value
    assert b.value == 0.0


def test_supertrend_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        SupertrendModel(scale=0)
