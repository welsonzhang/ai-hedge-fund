"""Unit tests for ChoppinessModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.choppiness import ChoppinessModel, _choppiness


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
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, rng=0.5))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_choppiness_helper_finite():
    highs = [101.0 + i for i in range(30)]
    lows = [99.0 + i for i in range(30)]
    closes = [100.0 + i for i in range(30)]
    ci = _choppiness(highs, lows, closes, 14)
    assert ci is not None
    assert 0.0 < ci < 100.0


def test_choppiness_emits_finite():
    model = ChoppinessModel(tilt=1.0, min_trend=0.0, scale=1.0)
    data = _Data(_series(60, 0.02))
    up = model.predict("AAPL", data.as_of, data)
    assert not up.metadata.get("abstained")
    assert "ci" in up.metadata
    assert 0.0 <= up.value <= 1.0


def test_choppiness_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ChoppinessModel(scale=0)
