"""Unit tests for RsSpyModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.rs_spy import RsSpyModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float, start: float = 100.0) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = start
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        px *= 1.0 + step
    return bars


class _Data:
    def __init__(self, by_ticker: dict[str, list[_Bar]]) -> None:
        self._by = by_ticker
        any_bars = next(iter(by_ticker.values()))
        self.as_of = any_bars[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        bars = self._by.get(ticker, [])
        return [b for b in bars if start <= b.time[:10] <= end]


def test_rs_spy_prefers_outperformer():
    model = RsSpyModel(tilt=1.0, min_rs=-1.0, scale=1.0)
    # AAPL up fast, SPY flat-ish
    data = _Data({"AAPL": _series(90, 0.02), "SPY": _series(90, 0.005)})
    out = model.predict("AAPL", data.as_of, data)
    data2 = _Data({"AAPL": _series(90, 0.002), "SPY": _series(90, 0.02)})
    under = model.predict("AAPL", data2.as_of, data2)
    assert out.metadata["rs"] > under.metadata["rs"]
    assert out.value >= under.value


def test_rs_spy_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        RsSpyModel(scale=0)
