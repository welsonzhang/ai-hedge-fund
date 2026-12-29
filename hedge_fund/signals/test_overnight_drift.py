"""Unit tests for OvernightDriftModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.overnight_drift import OvernightDriftModel


class _Bar:
    def __init__(self, time: str, o: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = max(o, c) * 1.01
        self.low = min(o, c) * 0.99
        self.close = c
        self.volume = 1_000_000.0


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_overnight_drift_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(50):
        # gap up then slight daytime rise
        o = px * 1.005
        c = o * 1.002
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, c))
        px = c
    model = OvernightDriftModel(tilt=1.0, min_drift=0.0, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "overnight_drift" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_overnight_drift_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        OvernightDriftModel(scale=0)


def test_overnight_drift_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        OvernightDriftModel(lookback_days=2)
