"""Unit tests for PairDistanceModel."""

from __future__ import annotations

from datetime import date, timedelta

from hedge_fund.signals.pair_distance import PairDistanceModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.close = close


def _path(start_px: float, *, n: int, end_ret: float, start: date) -> list[_Bar]:
    bars: list[_Bar] = []
    for i in range(n):
        d = (start + timedelta(days=i)).isoformat()
        px = start_px if i < n - 1 else start_px * (1.0 + end_ret)
        bars.append(_Bar(d, px))
    return bars


class _Prices:
    def __init__(self) -> None:
        start = date(2024, 1, 1)
        self._series = {
            "V": _path(100.0, n=40, end_ret=-0.10, start=start),
            "MA": _path(100.0, n=40, end_ret=+0.10, start=start),
            "AAPL": _path(100.0, n=40, end_ret=0.0, start=start),
        }
        self.as_of = (start + timedelta(days=39)).isoformat()

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._series.get(ticker, []) if start <= b.time[:10] <= end]


def test_pair_distance_overweights_laggard_vs_peer():
    model = PairDistanceModel(lookback_days=20, min_bars=15, tilt=1.0, scale=0.10)
    data = _Prices()
    v = model.predict("V", data.as_of, data)
    ma = model.predict("MA", data.as_of, data)
    assert v.value > ma.value
    assert v.metadata["peer"] == "MA"
    assert ma.value == 0.0


def test_pair_distance_no_peer_abstains():
    model = PairDistanceModel(lookback_days=20, min_bars=15, peers={"V": "MA", "MA": "V"})
    sig = model.predict("AAPL", _Prices().as_of, _Prices())
    assert sig.value == 0.0
    assert sig.metadata["reason"] == "no_peer"


def test_pair_distance_ew_floor():
    model = PairDistanceModel(lookback_days=20, min_bars=15, tilt=0.5)
    data = _Prices()
    ma = model.predict("MA", data.as_of, data)
    assert ma.value == 0.5


def test_pair_distance_rejects_nonpositive_halflife():
    import pytest

    with pytest.raises(ValueError, match="halflife"):
        PairDistanceModel(halflife_days=0)


def test_pair_distance_ewm_sets_metadata():
    model = PairDistanceModel(lookback_days=20, min_bars=15, tilt=1.0, halflife_days=5)
    data = _Prices()
    v = model.predict("V", data.as_of, data)
    assert v.metadata["halflife_days"] == 5
    assert v.value > 0.0
