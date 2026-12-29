"""Unit tests for FractalDimModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.fractal_dim import FractalDimModel, _higuchi_fd


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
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


def test_higuchi_fd_trending_low():
    closes = [100.0 + i for i in range(80)]
    fd = _higuchi_fd(closes, 8)
    assert fd is not None
    assert 0.5 < fd < 2.5


def test_fractal_dim_emits():
    model = FractalDimModel(tilt=1.0, max_fd=2.5, scale=1.0)
    data = _Data(_series(100, 0.01))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "fd" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_fractal_dim_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        FractalDimModel(scale=0)
