"""Unit tests for ZeroLagMacdModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.zero_lag_macd import ZeroLagMacdModel, _zl_macd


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


def test_zl_macd_helper_uptrend():
    closes = [100.0 * (1.01**i) for i in range(120)]
    out = _zl_macd(closes, 12, 26, 9)
    assert out is not None
    hist, delta = out
    assert hist > 0


def test_zl_macd_emits_finite():
    model = ZeroLagMacdModel(tilt=1.0, min_hist=-1e9, scale=0.01)
    data = _Data(_series(120, 0.01))
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained")
    assert "hist" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_zl_macd_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ZeroLagMacdModel(scale=0)
