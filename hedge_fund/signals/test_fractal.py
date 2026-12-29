"""Unit tests for FractalModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.fractal import FractalModel


class _Bar:
    def __init__(self, time: str, o: float, h: float, l: float, c: float) -> None:
        self.time = time
        self.open = o
        self.high = h
        self.low = l
        self.close = c
        self.volume = 1_000_000.0


def _trend_then_break(n: int = 40) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    # quiet lead-in
    for i in range(n - 7):
        px = 100.0 + i * 0.2
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px, px + 0.3, px - 0.3, px))
    # five bars forming a confirmed up-fractal at center, then two more, then break
    # indices: ... L2 L1 C R1 R2 break
    base = 110.0
    pattern = [
        (base, base + 0.5, base - 0.5, base),          # L2
        (base + 0.5, base + 1.0, base, base + 0.5),    # L1
        (base + 1.0, base + 5.0, base + 0.5, base + 2),  # C — fractal high
        (base + 0.5, base + 1.2, base, base + 0.5),    # R1
        (base, base + 0.8, base - 0.5, base),          # R2 (confirms)
        (base + 1, base + 2, base, base + 1.5),        # post
        (base + 6, base + 7, base + 5, base + 6.5),    # break above fractal
    ]
    for j, (o, h, l, c) in enumerate(pattern):
        bars.append(_Bar((day0 + timedelta(days=n - 7 + j)).isoformat(), o, h, l, c))
    return bars


def _flat(n: int = 40) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    return [
        _Bar((day0 + timedelta(days=i)).isoformat(), 100, 100.5, 99.5, 100)
        for i in range(n)
    ]


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_fractal_breakout_beats_flat():
    model = FractalModel(tilt=1.0, min_break=0.0, scale=0.03)
    brk = model.predict("AAPL", _Data(_trend_then_break()).as_of, _Data(_trend_then_break()))
    flat = model.predict("AAPL", _Data(_flat()).as_of, _Data(_flat()))
    assert brk.value >= flat.value
    assert brk.metadata.get("break", -1) >= 0


def test_fractal_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        FractalModel(scale=0)
