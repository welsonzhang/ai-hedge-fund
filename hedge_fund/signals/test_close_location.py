"""Unit tests for CloseLocationModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.close_location import CloseLocationModel


class _Bar:
    def __init__(self, time: str, *, open: float, high: float, low: float, close: float) -> None:
        self.time = time
        self.open = open
        self.high = high
        self.low = low
        self.close = close
        self.volume = 1_000_000


def test_close_location_prefers_closes_near_highs():
    start = date(2024, 1, 1)

    def path(*, close_frac: float) -> list[_Bar]:
        # close_frac 1.0 → close at high; 0.0 → close at low.
        bars: list[_Bar] = []
        px = 100.0
        for i in range(25):
            px *= 1.002
            high, low = px * 1.01, px * 0.99
            close = low + (high - low) * close_frac
            bars.append(
                _Bar(
                    (start + timedelta(days=i)).isoformat(),
                    open=px,
                    high=high,
                    low=low,
                    close=close,
                )
            )
        return bars

    class Data:
        def __init__(self):
            self._series = {"STRONG": path(close_frac=0.9), "WEAK": path(close_frac=0.1)}
            self.as_of = (start + timedelta(days=24)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    model = CloseLocationModel(lookback_days=20, min_bars=15, tilt=1.0)
    data = Data()
    strong = model.predict("STRONG", data.as_of, data)
    weak = model.predict("WEAK", data.as_of, data)
    assert strong.metadata["avg_clv"] > weak.metadata["avg_clv"]
    assert strong.value > weak.value
    assert weak.value == 0.0


def test_close_location_rejects_bad_lookback():
    with pytest.raises(ValueError, match="lookback"):
        CloseLocationModel(lookback_days=1)
