"""Unit tests for VzoModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vzo import VzoModel, _vzo


class _Bar:
    def __init__(self, time: str, c: float, vol: float = 1_000_000.0) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = vol


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, vol=1_000_000.0 + i * 1000))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_vzo_helper_positive_on_uptrend():
    closes = [100.0 * (1.01**i) for i in range(60)]
    vols = [1_000_000.0] * 60
    val = _vzo(closes, vols, 14)
    assert val is not None
    assert val > 0


def test_vzo_emits_finite():
    model = VzoModel(tilt=1.0, min_vzo=-100.0, scale=100.0)
    data = _Data(_series(80, 0.01))
    up = model.predict("AAPL", data.as_of, data)
    assert not up.metadata.get("abstained")
    assert "vzo" in up.metadata
    assert 0.0 <= up.value <= 1.0


def test_vzo_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VzoModel(scale=0)
