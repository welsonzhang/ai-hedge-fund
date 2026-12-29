"""Unit tests for StiffnessModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.stiffness import StiffnessModel, _stiffness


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


def test_stiffness_helper_high_on_uptrend():
    closes = [100.0 * (1.01**i) for i in range(200)]
    val = _stiffness(closes, 100, 60)
    assert val is not None
    assert val > 0.8


def test_stiffness_emits_finite():
    model = StiffnessModel(tilt=1.0, min_stiff=0.0, scale=1.0)
    data = _Data(_series(200, 0.01))
    up = model.predict("AAPL", data.as_of, data)
    assert not up.metadata.get("abstained")
    assert "stiff" in up.metadata
    assert 0.0 <= up.value <= 1.0


def test_stiffness_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        StiffnessModel(scale=0)
