"""Unit tests for FramaModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.frama import FramaModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c * 1.01
        self.low = c * 0.99
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_frama_tracks_uptrend():
    model = FramaModel(tilt=1.0, min_dist=0.0, scale=0.04)
    up = model.predict("AAPL", _Data(_series(60, 0.02)).as_of, _Data(_series(60, 0.02)))
    assert not up.metadata.get("abstained")
    assert up.metadata["frama"] > 0
    assert up.metadata["dist"] > 0
    assert 0.0 < up.value <= 1.0


def test_frama_rejects_odd_lookback():
    with pytest.raises(ValueError, match="even"):
        FramaModel(lookback_days=15)


def test_frama_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        FramaModel(scale=0)
