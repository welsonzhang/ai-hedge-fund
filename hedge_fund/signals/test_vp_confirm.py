"""Unit tests for VpConfirmModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vp_confirm import VpConfirmModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float, v: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = v


def _bars(n: int, *, last_clv_high: bool = True, last_vol_high: bool = True) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    out = []
    px = 100.0
    for i in range(n):
        is_last = i == n - 1
        vol = 2_000_000.0 if (is_last and last_vol_high) else 1_000_000.0
        if is_last and last_clv_high:
            o, h, l, c = px, px + 2, px - 0.5, px + 1.8
        elif is_last:
            o, h, l, c = px, px + 0.5, px - 2, px - 1.5
        else:
            o, h, l, c = px, px + 1, px - 1, px + 0.2
        out.append(_Bar((day0 + timedelta(days=i)).isoformat(), o, h, l, c, vol))
        px *= 1.001
    return out


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_vp_confirm_emits_when_confirmed():
    model = VpConfirmModel(tilt=1.0, min_rel_vol=1.05, min_clv=0.0, scale=1.0)
    data = _Data(_bars(50, last_clv_high=True, last_vol_high=True))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert sig.value > 0.0
    assert sig.metadata["rel_vol"] > 1.0


def test_vp_confirm_zero_when_volume_weak():
    model = VpConfirmModel(tilt=1.0, min_rel_vol=1.5, min_clv=0.0, scale=1.0)
    data = _Data(_bars(50, last_clv_high=True, last_vol_high=False))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert sig.value == 0.0


def test_vp_confirm_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VpConfirmModel(scale=0)
