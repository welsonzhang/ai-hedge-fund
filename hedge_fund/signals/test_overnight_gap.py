"""Unit tests for OvernightGapModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.overnight_gap import OvernightGapModel


class _Bar:
    def __init__(self, time: str, *, open: float, close: float) -> None:
        self.time = time
        self.open = open
        self.close = close
        self.high = max(open, close)
        self.low = min(open, close)
        self.volume = 1_000_000


def test_overnight_gap_prefers_up_gap():
    start = date(2024, 1, 1)
    flat = [_Bar((start + timedelta(days=i)).isoformat(), open=100.0, close=100.0) for i in range(5)]
    gap_up = list(flat)
    gap_up[-1] = _Bar(gap_up[-1].time, open=103.0, close=104.0)
    gap_down = list(flat)
    gap_down[-1] = _Bar(gap_down[-1].time, open=97.0, close=98.0)

    class Data:
        def __init__(self, bars):
            self._bars = bars
            self.as_of = bars[-1].time

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._bars if start <= b.time[:10] <= end]

    model = OvernightGapModel(tilt=1.0, scale=0.02)
    up = model.predict("AAPL", Data(gap_up).as_of, Data(gap_up))
    down = model.predict("AAPL", Data(gap_down).as_of, Data(gap_down))
    assert up.value > down.value
    assert down.value == 0.0


def test_overnight_gap_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        OvernightGapModel(scale=0)
