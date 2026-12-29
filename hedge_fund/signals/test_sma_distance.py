"""Unit tests for SmaDistanceModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.sma_distance import SmaDistanceModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close
        self.low = close
        self.volume = 1_000_000


def _flat_then(n: int, last: float, base: float = 100.0) -> list[_Bar]:
    start = date(2024, 1, 1)
    bars = [_Bar((start + timedelta(days=i)).isoformat(), base) for i in range(n - 1)]
    bars.append(_Bar((start + timedelta(days=n - 1)).isoformat(), last))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_sma_distance_prefers_above_sma():
    up = _flat_then(55, 110.0)
    down = _flat_then(55, 90.0)
    model = SmaDistanceModel(lookback_days=50, tilt=1.0, scale=0.05)
    a = model.predict("AAPL", _Data(up).as_of, _Data(up))
    b = model.predict("AAPL", _Data(down).as_of, _Data(down))
    assert a.value > b.value
    assert b.value == 0.0


def test_sma_distance_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        SmaDistanceModel(scale=0)
