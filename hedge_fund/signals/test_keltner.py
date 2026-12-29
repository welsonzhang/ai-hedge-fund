"""Unit tests for KeltnerModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.keltner import KeltnerModel


class _Bar:
    def __init__(self, time: str, close: float, high: float | None = None, low: float | None = None) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close * 1.005 if high is None else high
        self.low = close * 0.995 if low is None else low
        self.volume = 1_000_000.0


def _flat_then_spike(n_flat: int, spike: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = [_Bar((day0 + timedelta(days=i)).isoformat(), 100.0) for i in range(n_flat)]
    bars.append(_Bar((day0 + timedelta(days=n_flat)).isoformat(), spike, high=spike * 1.01, low=spike * 0.99))
    return bars


def _flat(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    return [_Bar((day0 + timedelta(days=i)).isoformat(), 100.0) for i in range(n)]


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_keltner_prefers_upper_breakout():
    up = _flat_then_spike(40, 112.0)
    flat = _flat(41)
    model = KeltnerModel(lookback_days=20, atr_mult=1.5, tilt=1.0, scale=0.05)
    a = model.predict("AAPL", _Data(up).as_of, _Data(up))
    b = model.predict("AAPL", _Data(flat).as_of, _Data(flat))
    assert a.value > b.value
    assert b.value == 0.0


def test_keltner_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        KeltnerModel(scale=0)
