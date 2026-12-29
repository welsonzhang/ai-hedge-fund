"""Unit tests for ChandeFoModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.chande_fo import ChandeFoModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.01
        self.low = close * 0.99
        self.volume = 1_000_000.0


def _dump_tail(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n - 1):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.002
    bars.append(_Bar((day0 + timedelta(days=n - 1)).isoformat(), px * 0.92))
    return bars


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


def test_chande_fo_prefers_dump():
    dump = _dump_tail(40)
    up = _path(40, 90.0, 140.0)
    model = ChandeFoModel(lookback_days=14, tilt=1.0, max_cfo=0.0, scale=2.0)
    a = model.predict("AAPL", _Data(dump).as_of, _Data(dump))
    b = model.predict("AAPL", _Data(up).as_of, _Data(up))
    assert a.metadata["cfo"] < b.metadata["cfo"]
    assert a.value >= b.value
    assert a.value > 0.0


def test_chande_fo_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ChandeFoModel(scale=0)
