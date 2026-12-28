"""Unit tests for GapFadeModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.gap_fade import GapFadeModel


class _Bar:
    def __init__(self, time: str, *, open: float, close: float) -> None:
        self.time = time
        self.open = open
        self.close = close
        self.high = max(open, close)
        self.low = min(open, close)
        self.volume = 1_000_000


def test_gap_fade_prefers_down_gap_recovery():
    start = date(2024, 1, 1)
    flat = [_Bar((start + timedelta(days=i)).isoformat(), open=100.0, close=100.0) for i in range(5)]
    fade = list(flat)
    fade[-1] = _Bar(fade[-1].time, open=97.0, close=99.0)
    up_gap = list(flat)
    up_gap[-1] = _Bar(up_gap[-1].time, open=103.0, close=104.0)

    class Data:
        def __init__(self, bars):
            self._bars = bars
            self.as_of = bars[-1].time

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._bars if start <= b.time[:10] <= end]

    model = GapFadeModel(tilt=1.0, scale=0.02)
    a = model.predict("AAPL", Data(fade).as_of, Data(fade))
    b = model.predict("AAPL", Data(up_gap).as_of, Data(up_gap))
    assert a.value > b.value
    assert b.value == 0.0


def test_gap_fade_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        GapFadeModel(scale=0)
