"""Unit tests for HurstModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.hurst import HurstModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _oscillating(n: int) -> list[_Bar]:
    """Alternating up/down → mean-reverting-ish path ending on a down day."""
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.01 if i % 2 == 0 else 0.99
    # ensure last step is down
    if len(bars) >= 2 and bars[-1].close >= bars[-2].close:
        bars[-1] = _Bar(bars[-1].time, bars[-2].close * 0.98)
    return bars


def _trending(n: int) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.02
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_hurst_emits_on_oscillating_dip():
    model = HurstModel(tilt=1.0, max_hurst=0.9, scale=0.5)
    sig = model.predict("AAPL", _Data(_oscillating(100)).as_of, _Data(_oscillating(100)))
    assert not sig.metadata.get("abstained")
    assert "hurst" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_hurst_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        HurstModel(scale=0)
