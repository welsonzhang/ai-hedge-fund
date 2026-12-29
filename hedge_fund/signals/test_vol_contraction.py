"""Unit tests for VolContractionModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vol_contraction import VolContractionModel


class _Bar:
    def __init__(self, time: str, *, high: float, low: float, close: float) -> None:
        self.time = time
        self.open = close
        self.high = high
        self.low = low
        self.close = close
        self.volume = 1_000_000


def _quiet_then(n: int, *, last_high: float, last_low: float) -> list[_Bar]:
    start = date(2024, 1, 1)
    bars = [
        _Bar((start + timedelta(days=i)).isoformat(), high=102.0, low=98.0, close=100.0)
        for i in range(n - 1)
    ]
    bars.append(
        _Bar((start + timedelta(days=n - 1)).isoformat(), high=last_high, low=last_low, close=100.0)
    )
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_vol_contraction_prefers_squeeze():
    squeeze = _quiet_then(30, last_high=100.5, last_low=99.5)
    expand = _quiet_then(30, last_high=110.0, last_low=90.0)
    model = VolContractionModel(tilt=1.0, max_atr_ratio=1.0, scale=0.5)
    a = model.predict("AAPL", _Data(squeeze).as_of, _Data(squeeze))
    b = model.predict("AAPL", _Data(expand).as_of, _Data(expand))
    assert a.value > b.value
    assert b.value == 0.0


def test_vol_contraction_rejects_bad_scale():
    with pytest.raises(ValueError, match="max_atr_ratio|scale"):
        VolContractionModel(scale=0)
