"""Unit tests for BollingerZModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.bollinger_z import BollingerZModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.open = close
        self.close = close
        self.high = close
        self.low = close
        self.volume = 1_000_000


def _series(n: int, *, last: float, base: float = 100.0) -> list[_Bar]:
    start = date(2024, 1, 1)
    bars = [_Bar((start + timedelta(days=i)).isoformat(), base) for i in range(n - 1)]
    bars.append(_Bar((start + timedelta(days=n - 1)).isoformat(), last))
    return bars


class _Data:
    def __init__(self, bars: list[_Bar]) -> None:
        self._bars = bars
        self.as_of = bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._bars if start <= b.time[:10] <= end]


def test_bollinger_z_prefers_upper_stretch():
    up = _series(25, last=120.0)
    down = _series(25, last=80.0)
    model = BollingerZModel(lookback_days=20, tilt=1.0, scale=2.0, min_z=0.0)
    high = model.predict("AAPL", _Data(up).as_of, _Data(up))
    low = model.predict("AAPL", _Data(down).as_of, _Data(down))
    assert high.value > low.value
    assert low.value == 0.0
    assert high.metadata["z"] > 0


def test_bollinger_z_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        BollingerZModel(scale=0)
