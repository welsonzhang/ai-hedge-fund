"""Unit tests for VhfModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vhf import VhfModel, _vhf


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


def test_vhf_helper_trending_high():
    closes = [100.0 + i for i in range(40)]
    out = _vhf(closes, 28)
    assert out is not None
    vhf, net = out
    assert net > 0
    assert vhf > 0.9


def test_vhf_emits_on_uptrend():
    model = VhfModel(tilt=1.0, min_vhf=0.2, scale=0.5)
    data = _Data(_series(80, 0.01))
    up = model.predict("AAPL", data.as_of, data)
    assert not up.metadata.get("abstained")
    assert up.metadata["vhf"] > 0.5
    assert 0.0 < up.value <= 1.0


def test_vhf_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VhfModel(scale=0)
