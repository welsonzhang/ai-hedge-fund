"""Unit tests for ClvTrendModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.clv_trend import ClvTrendModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _rising_clv(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    out = []
    px = 100.0
    for i in range(n):
        # progressively close nearer the high
        frac = i / max(n - 1, 1)
        h, l = px + 2, px - 2
        c = l + (h - l) * (0.3 + 0.6 * frac)
        out.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, h, l, c))
        px *= 1.001
    return out


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_clv_trend_emits():
    model = ClvTrendModel(tilt=1.0, min_slope=0.0, scale=1.0, require_positive_level=False)
    data = _Data(_rising_clv(40))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert sig.metadata["slope"] > 0
    assert 0.0 <= sig.value <= 1.0


def test_clv_trend_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ClvTrendModel(scale=0)


def test_clv_trend_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        ClvTrendModel(lookback_days=2)
