"""Unit tests for VolumeFlowModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.volume_flow import VolumeFlowModel, _vfi


class _Bar:
    def __init__(self, time: str, c: float, v: float = 1_000_000.0) -> None:
        self.time = time
        self.open = c
        self.high = c * 1.01
        self.low = c * 0.99
        self.close = c
        self.volume = v


def _series(n: int, step: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, 1e6 + i * 1e4))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_vfi_helper_uptrend():
    bars = _series(80, 0.01)
    highs = [b.high for b in bars]
    lows = [b.low for b in bars]
    closes = [b.close for b in bars]
    vols = [b.volume for b in bars]
    vfi = _vfi(highs, lows, closes, vols, 26, 0.2)
    assert vfi is not None


def test_volume_flow_emits_finite():
    model = VolumeFlowModel(tilt=1.0, min_vfi=-1.0, scale=1.0)
    data = _Data(_series(80, 0.01))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "vfi" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_volume_flow_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VolumeFlowModel(scale=0)
