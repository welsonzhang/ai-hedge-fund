"""Unit tests for PviModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.pvi import PviModel


class _Bar:
    def __init__(self, time: str, close: float, volume: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.01
        self.low = close * 0.99
        self.volume = volume


def _path(n: int, start_px: float, end_px: float, *, rising_vol: bool) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(n):
        t = i / max(1, n - 1)
        px = start_px + (end_px - start_px) * t
        vol = 500_000.0 + 40_000.0 * i if rising_vol else 2_000_000.0 - 30_000.0 * i
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, vol))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_pvi_prefers_loud_uptrend():
    loud = _path(40, 90.0, 140.0, rising_vol=True)
    quiet = _path(40, 90.0, 140.0, rising_vol=False)
    model = PviModel(lookback_days=20, tilt=1.0, min_pvi_chg=0.0, scale=0.05)
    a = model.predict("AAPL", _Data(loud).as_of, _Data(loud))
    b = model.predict("AAPL", _Data(quiet).as_of, _Data(quiet))
    assert a.value >= b.value
    assert a.value > 0.0


def test_pvi_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        PviModel(scale=0)
