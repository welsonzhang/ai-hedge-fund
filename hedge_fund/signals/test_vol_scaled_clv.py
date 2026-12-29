"""Unit tests for VolScaledClvModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vol_scaled_clv import VolScaledClvModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _bars(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    out = []
    px = 100.0
    for i in range(n):
        # tight range, close near high
        h, l = px + 0.5, px - 0.5
        c = px + 0.4
        out.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, h, l, c))
        px *= 1.001
    return out


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_vol_scaled_clv_emits():
    model = VolScaledClvModel(tilt=1.0, min_score=0.0, scale=100.0, min_clv=0.0)
    data = _Data(_bars(40))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "score" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_vol_scaled_clv_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VolScaledClvModel(scale=0)


def test_vol_scaled_clv_rejects_short_atr():
    with pytest.raises(ValueError, match="atr_days"):
        VolScaledClvModel(atr_days=1)
