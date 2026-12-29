"""Unit tests for DrawdownRecoveryModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.drawdown_recovery import DrawdownRecoveryModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_drawdown_recovery_emits():
    day0 = date(2024, 1, 1)
    bars = []
    # rise, dip, recover past start — need >= min_bars (80)
    path = [100.0]
    for i in range(40):
        path.append(path[-1] * 1.008)
    for i in range(20):
        path.append(path[-1] * 0.985)
    for i in range(40):
        path.append(path[-1] * 1.012)
    for i, px in enumerate(path):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
    model = DrawdownRecoveryModel(tilt=1.0, min_recovery=0.0, scale=1.0, min_bars=60)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "recovery" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_drawdown_recovery_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        DrawdownRecoveryModel(scale=0)


def test_drawdown_recovery_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        DrawdownRecoveryModel(lookback_days=5)
