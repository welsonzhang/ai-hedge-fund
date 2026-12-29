"""Unit tests for Nr7Model."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.nr7 import Nr7Model


class _Bar:
    def __init__(self, time: str, close: float, *, high: float, low: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = high
        self.low = low
        self.volume = 1_000_000


def _bars_nr() -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    # pad + 6 wide bars then 1 narrow bar closing upper half
    for i in range(12):
        d = (day0 + timedelta(days=i)).isoformat()
        if i < 11:
            bars.append(_Bar(d, 100.0, high=105.0, low=95.0))
        else:
            bars.append(_Bar(d, 101.0, high=101.5, low=100.0))
    return bars


def _bars_wide() -> list[_Bar]:
    """Last bar is widest — not NR."""
    day0 = date(2024, 1, 1)
    bars = []
    for i in range(12):
        d = (day0 + timedelta(days=i)).isoformat()
        if i < 11:
            bars.append(_Bar(d, 100.0, high=102.0, low=98.0))
        else:
            bars.append(_Bar(d, 100.0, high=110.0, low=90.0))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_nr7_fires_on_narrow_upper_half():
    nr = _bars_nr()
    wide = _bars_wide()
    model = Nr7Model(lookback_days=7, tilt=1.0, require_upper_half=True)
    a = model.predict("AAPL", _Data(nr).as_of, _Data(nr))
    b = model.predict("AAPL", _Data(wide).as_of, _Data(wide))
    assert a.value == 1.0
    assert b.value == 0.0


def test_nr7_rejects_bad_lookback():
    with pytest.raises(ValueError, match="lookback"):
        Nr7Model(lookback_days=1)
