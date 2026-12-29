"""Unit tests for KlingerModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.klinger import KlingerModel


class _Bar:
    def __init__(self, time: str, c: float, v: float) -> None:
        self.time = time
        self.open = c
        self.high = c * 1.01
        self.low = c * 0.99
        self.close = c
        self.volume = v


def _up_vol(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, 2_000_000.0))
        px *= 1.01
    return bars


def _dn_vol(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, 2_000_000.0))
        px *= 0.99
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_klinger_prefers_up_volume_force():
    model = KlingerModel(tilt=1.0, min_kvo=0.0, scale=1e7)
    a = model.predict("AAPL", _Data(_up_vol(100)).as_of, _Data(_up_vol(100)))
    b = model.predict("AAPL", _Data(_dn_vol(100)).as_of, _Data(_dn_vol(100)))
    assert a.value > b.value
    assert b.value == 0.0


def test_klinger_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        KlingerModel(scale=0)
