"""Unit tests for ChaikinVolModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.chaikin_vol import ChaikinVolModel


class _Bar:
    def __init__(self, time: str, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = c
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _ranges(n: int, widths: list[float]) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        w = widths[i % len(widths)]
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px + w / 2, px - w / 2, px))
        px += 0.1
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_chaikin_vol_prefers_contraction():
    model = ChaikinVolModel(tilt=1.0, max_cv=0.0, scale=0.15)
    # Wide then narrow → contraction (negative CV)
    contract = _ranges(50, [4.0] * 25 + [1.0] * 25)
    expand = _ranges(50, [1.0] * 25 + [4.0] * 25)
    a = model.predict("AAPL", _Data(contract).as_of, _Data(contract))
    b = model.predict("AAPL", _Data(expand).as_of, _Data(expand))
    assert a.value > b.value
    assert b.value == 0.0


def test_chaikin_vol_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ChaikinVolModel(scale=0)
