"""Unit tests for AdaptiveCciModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.adaptive_cci import AdaptiveCciModel, _cci, _er


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c * 1.01
        self.low = c * 0.99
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


def test_er_and_cci_helpers():
    closes = [100.0 + i for i in range(40)]
    assert _er(closes, 20) is not None
    assert _er(closes, 20) > 0.9
    typs = closes[-20:]
    assert _cci(typs) is not None


def test_adaptive_cci_emits_on_uptrend():
    model = AdaptiveCciModel(tilt=1.0, min_cci=0.0, scale=200.0)
    data = _Data(_series(80, 0.01))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "cci" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_adaptive_cci_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        AdaptiveCciModel(scale=0)
