"""Unit tests for RaviModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.ravi import RaviModel, _ravi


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


def test_ravi_helper_uptrend():
    closes = [100.0 * (1.01**i) for i in range(80)]
    out = _ravi(closes, 7, 65)
    assert out is not None
    ravi, signed = out
    assert signed > 0
    assert ravi > 0


def test_ravi_emits_on_uptrend():
    model = RaviModel(tilt=1.0, min_ravi=0.0, scale=0.1)
    data = _Data(_series(100, 0.01))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert sig.metadata["ravi"] > 0
    assert 0.0 < sig.value <= 1.0


def test_ravi_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        RaviModel(scale=0)
