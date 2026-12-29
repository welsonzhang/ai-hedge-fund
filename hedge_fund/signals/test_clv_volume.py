"""Unit tests for ClvVolumeModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.clv_volume import ClvVolumeModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float, v: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = v


def _bars(n: int, *, high_clv: bool = True, high_vol: bool = True) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    out = []
    px = 100.0
    for i in range(n):
        is_last = i == n - 1
        vol = 2_500_000.0 if (is_last and high_vol) else 1_000_000.0
        if is_last and high_clv:
            o, h, l, c = px, px + 2, px - 0.5, px + 1.8
        else:
            o, h, l, c = px, px + 1, px - 1, px
        out.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, h, l, c, vol))
        px *= 1.001
    return out


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_clv_volume_emits():
    model = ClvVolumeModel(tilt=1.0, min_clv=0.0, min_rel_vol=1.0, scale=1.0)
    data = _Data(_bars(50, high_clv=True, high_vol=True))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert sig.value > 0.0


def test_clv_volume_zero_when_weak():
    model = ClvVolumeModel(tilt=1.0, min_clv=0.5, min_rel_vol=2.0, scale=1.0)
    data = _Data(_bars(50, high_clv=False, high_vol=False))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert sig.value == 0.0


def test_clv_volume_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ClvVolumeModel(scale=0)
