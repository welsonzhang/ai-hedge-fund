"""Unit tests for DemaModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.dema import DemaModel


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


def test_dema_tracks_price_from_below_in_uptrend():
    model = DemaModel(tilt=1.0, min_dist=0.0, scale=0.04)
    up = model.predict("AAPL", _Data(_series(70, 0.02)).as_of, _Data(_series(70, 0.02)))
    assert not up.metadata.get("abstained")
    assert up.metadata["dema"] > 0
    assert up.metadata["dist"] > 0
    assert 0.0 < up.value <= 1.0


def test_dema_emits_on_downtrend_too():
    model = DemaModel(tilt=1.0, min_dist=0.0, scale=0.04)
    dn = model.predict("AAPL", _Data(_series(70, -0.02)).as_of, _Data(_series(70, -0.02)))
    assert not dn.metadata.get("abstained")
    assert "dema" in dn.metadata and "dist" in dn.metadata



def test_dema_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        DemaModel(scale=0)
