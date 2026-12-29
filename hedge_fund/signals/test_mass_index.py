"""Unit tests for MassIndexModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.mass_index import MassIndexModel


class _Bar:
    def __init__(self, time: str, close: float, span: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close + span / 2
        self.low = close - span / 2
        self.volume = 1_000_000.0


def _bars(n: int, *, span_start: float, span_end: float) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    out = []
    for i in range(n):
        t = i / max(1, n - 1)
        span = span_start + (span_end - span_start) * t
        out.append(_Bar((day0 + timedelta(days=i)).isoformat(), 100.0, span))
    return out


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_mass_index_prefers_expanding_range():
    wide = _bars(60, span_start=1.0, span_end=8.0)
    narrow = _bars(60, span_start=2.0, span_end=0.5)
    model = MassIndexModel(lookback_days=25, ema_days=9, tilt=1.0, min_mi=20.0, scale=10.0)
    a = model.predict("AAPL", _Data(wide).as_of, _Data(wide))
    b = model.predict("AAPL", _Data(narrow).as_of, _Data(narrow))
    assert a.value >= b.value


def test_mass_index_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        MassIndexModel(scale=0)
