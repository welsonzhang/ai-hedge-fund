"""Unit tests for PriceVolumeCorrModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.price_volume_corr import PriceVolumeCorrModel, _corr


class _Bar:
    def __init__(self, time: str, c: float, v: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = v


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_corr_helper():
    xs = [float(i) for i in range(30)]
    ys = [2.0 * x + 0.1 for x in xs]
    assert _corr(xs, ys) is not None
    assert _corr(xs, ys) > 0.9


def test_price_volume_corr_emits():
    day0 = date(2024, 1, 1)
    bars = []
    px, vol = 100.0, 1_000_000.0
    for i in range(80):
        # up days with rising volume → positive pv corr
        up = i % 2 == 0
        px *= 1.01 if up else 0.995
        vol *= 1.05 if up else 0.97
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, vol))
    model = PriceVolumeCorrModel(tilt=1.0, min_corr=0.0, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "pv_corr" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_price_volume_corr_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        PriceVolumeCorrModel(scale=0)
