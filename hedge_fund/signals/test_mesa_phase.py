"""Unit tests for MesaPhaseModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.mesa_phase import MesaPhaseModel, _mesa_dphase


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


def test_mesa_dphase_finite():
    closes = [100.0 + 5 * ((i % 20) / 20.0) for i in range(80)]
    dp = _mesa_dphase(closes)
    assert dp is not None
    assert abs(dp) < 10


def test_mesa_phase_emits_finite():
    model = MesaPhaseModel(tilt=1.0, min_dphase=-1.0, scale=1.0)
    data = _Data(_series(100, 0.005))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "dphase" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_mesa_phase_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        MesaPhaseModel(scale=0)
