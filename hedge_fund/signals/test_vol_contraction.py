"""Unit tests for VolContractionModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.vol_contraction import VolContractionModel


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
        # early wide range, late narrow + uptrend
        width = 3.0 if i < n // 2 else 0.8
        h, l = px + width, px - width
        c = px + 0.3
        out.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, h, l, c))
        px *= 1.004
    return out


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_vol_contraction_emits():
    model = VolContractionModel(tilt=1.0, min_ret=0.0, max_ratio=1.5, scale=1.0)
    data = _Data(_bars(80))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "ratio" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_vol_contraction_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        VolContractionModel(scale=0)


def test_vol_contraction_rejects_bad_windows():
    with pytest.raises(ValueError, match="long_atr"):
        VolContractionModel(short_atr=20, long_atr=10)
