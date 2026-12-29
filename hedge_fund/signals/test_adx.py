"""Unit tests for AdxModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.adx import AdxModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.02
        self.low = close * 0.98
        self.volume = 1_000_000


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


def test_adx_prefers_trending():
    up = _path(80, 100.0, 160.0)
    flat = _path(80, 100.0, 101.0)
    model = AdxModel(lookback_days=14, tilt=1.0, min_adx=20.0, scale=30.0)
    a = model.predict("AAPL", _Data(up).as_of, _Data(up))
    b = model.predict("AAPL", _Data(flat).as_of, _Data(flat))
    assert a.value >= b.value


def test_adx_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        AdxModel(scale=0)
