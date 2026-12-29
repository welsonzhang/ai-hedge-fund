"""Unit tests for TtmSqueezeModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.ttm_squeeze import TtmSqueezeModel


class _Bar:
    def __init__(self, time: str, c: float, rng: float = 1.0) -> None:
        self.time = time
        self.open = c
        self.high = c + rng
        self.low = c - rng
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, rng=1.0 + (i % 5) * 0.2))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_ttm_emits_finite():
    model = TtmSqueezeModel(tilt=1.0, min_mom=-10.0, scale=1.0)
    data = _Data(_series(100, 0.01))
    up = model.predict("AAPL", data.as_of, data)
    assert not up.metadata.get("abstained")
    assert "score" in up.metadata
    assert 0.0 <= up.value <= 1.0


def test_ttm_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        TtmSqueezeModel(scale=0)
