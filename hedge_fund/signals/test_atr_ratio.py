"""Unit tests for AtrRatioModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.atr_ratio import AtrRatioModel


class _Bar:
    def __init__(self, time: str, *, high: float, low: float, close: float) -> None:
        self.time = time
        self.open = close
        self.high = high
        self.low = low
        self.close = close
        self.volume = 1_000_000


def _quiet_then_spike(n: int = 30) -> tuple[list[_Bar], list[_Bar]]:
    start = date(2024, 1, 1)
    quiet = [
        _Bar((start + timedelta(days=i)).isoformat(), high=101.0, low=99.0, close=100.0)
        for i in range(n)
    ]
    spike = list(quiet)
    spike[-1] = _Bar(spike[-1].time, high=110.0, low=90.0, close=100.0)
    return quiet, spike


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_atr_ratio_prefers_expansion():
    quiet, spike = _quiet_then_spike()
    model = AtrRatioModel(tilt=1.0, min_atr_ratio=1.0, scale=1.0)
    a = model.predict("AAPL", _Data(spike).as_of, _Data(spike))
    b = model.predict("AAPL", _Data(quiet).as_of, _Data(quiet))
    assert a.value > b.value


def test_atr_ratio_rejects_bad_scale():
    with pytest.raises(ValueError, match="min_atr_ratio|scale"):
        AtrRatioModel(scale=0)
