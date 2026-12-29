"""Unit tests for HilbertModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.hilbert import HilbertModel, _hilbert_disc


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


def test_hilbert_helper_finite():
    closes = [100.0 + i * 0.5 for i in range(80)]
    disc = _hilbert_disc(closes)
    assert disc is not None
    assert -1.0 <= disc <= 1.0


def test_hilbert_emits_finite():
    model = HilbertModel(tilt=1.0, min_disc=-1.0, scale=1.0)
    data = _Data(_series(80, 0.01))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "disc" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_hilbert_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        HilbertModel(scale=0)
