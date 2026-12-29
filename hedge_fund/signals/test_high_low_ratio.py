"""Unit tests for HighLowRatioModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.high_low_ratio import HighLowRatioModel


class _Bar:
    def __init__(self, time: str, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = c
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_high_low_ratio_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(60):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px + 2, px - 2, px + 1.5))
        px *= 1.005
    model = HighLowRatioModel(tilt=1.0, min_score=0.0, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "hl_score" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_high_low_ratio_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        HighLowRatioModel(scale=0)


def test_high_low_ratio_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        HighLowRatioModel(lookback_days=2)
