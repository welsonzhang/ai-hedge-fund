"""Unit tests for ProjectionModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.projection import ProjectionModel, _projection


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


def test_projection_helper_tracks_trend():
    closes = [100.0 + i for i in range(30)]
    proj = _projection(closes, 14)
    assert proj is not None
    assert proj > closes[-1]  # uptrend projects ahead


def test_projection_emits_finite():
    model = ProjectionModel(tilt=1.0, min_z=-5.0, scale=2.0)
    data = _Data(_series(60, 0.01))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "z" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_projection_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ProjectionModel(scale=0)
