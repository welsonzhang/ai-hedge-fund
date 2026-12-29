"""Unit tests for RetZModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.ret_z import RetZModel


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


def _dump_tail(n: int) -> list[_Bar]:
    """Mostly flat then a sharp dump → negative z on last bar."""
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n - 1):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.001
    bars.append(_Bar((day0 + timedelta(days=n - 1)).isoformat(), px * 0.90))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_ret_z_prefers_dump():
    dump = _dump_tail(40)
    # Steady uptrend ends with a positive last return → z > 0 → hard=0.
    rally = _path(40, 90.0, 140.0)
    model = RetZModel(lookback_days=20, tilt=1.0, max_z=-0.5, scale=1.5)
    a = model.predict("AAPL", _Data(dump).as_of, _Data(dump))
    b = model.predict("AAPL", _Data(rally).as_of, _Data(rally))
    assert a.metadata["z"] < b.metadata["z"]
    assert a.value > b.value
    assert b.value == 0.0


def test_ret_z_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        RetZModel(scale=0)
