"""Unit tests for ReturnEntropyModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.return_entropy import ReturnEntropyModel, _sign_entropy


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


def test_sign_entropy_helper():
    # all up → entropy ~ 0
    assert _sign_entropy([0.01] * 40) == 0.0
    # 50/50 → entropy ~ 1
    mixed = [0.01 if i % 2 == 0 else -0.01 for i in range(40)]
    h = _sign_entropy(mixed)
    assert h is not None
    assert h > 0.9


def test_return_entropy_emits():
    day0 = date(2024, 1, 1)
    # mostly up days → low entropy + positive mean
    bars = []
    px = 100.0
    for i in range(60):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.01 if i % 5 != 0 else 0.998
    model = ReturnEntropyModel(tilt=1.0, max_entropy=1.0, scale=1.0)
    data = _Data(bars)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "entropy" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_return_entropy_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ReturnEntropyModel(scale=0)
