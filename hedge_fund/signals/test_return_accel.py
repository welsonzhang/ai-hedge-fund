"""Unit tests for ReturnAccelModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.return_accel import ReturnAccelModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close
        self.low = close
        self.volume = 1_000_000


def _linear(n: int, start: float, end: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(n):
        t = i / max(1, n - 1)
        px = start + (end - start) * t
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_return_accel_prefers_speeding_up():
    # Flat then rise → positive accel; rise then flat → low/zero accel.
    accel_up = _linear(21, 100.0, 100.0)  # flat first
    # overwrite second half to climb
    mid = len(accel_up) // 2
    for i in range(mid, len(accel_up)):
        accel_up[i] = _Bar(accel_up[i].time, 100.0 + (i - mid) * 2.0)
    decelerate = _linear(21, 100.0, 140.0)
    for i in range(mid, len(decelerate)):
        decelerate[i] = _Bar(decelerate[i].time, decelerate[mid].close)

    model = ReturnAccelModel(lookback_days=20, tilt=1.0, scale=0.10)
    up = model.predict("AAPL", _Data(accel_up).as_of, _Data(accel_up))
    down = model.predict("AAPL", _Data(decelerate).as_of, _Data(decelerate))
    assert up.value > down.value
    assert down.value == 0.0


def test_return_accel_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ReturnAccelModel(scale=0)
