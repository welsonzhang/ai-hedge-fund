"""Unit tests for StatArbModel (residual vs SPY)."""

from __future__ import annotations

from datetime import date, timedelta

from hedge_fund.signals.stat_arb import StatArbModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.close = close


def _dated_path(start_px: float, *, n: int, end_ret: float, start: date) -> list[_Bar]:
    bars: list[_Bar] = []
    for i in range(n):
        d = (start + timedelta(days=i)).isoformat()
        px = start_px if i < n - 1 else start_px * (1.0 + end_ret)
        bars.append(_Bar(d, px))
    return bars


class _Prices:
    """Synthetic price client: SPY up 10%; AAPL lags; MSFT leads."""

    def __init__(self) -> None:
        start = date(2024, 1, 1)
        self._series = {
            "SPY": _dated_path(100.0, n=40, end_ret=+0.10, start=start),
            "AAPL": _dated_path(100.0, n=40, end_ret=-0.10, start=start),
            "MSFT": _dated_path(100.0, n=40, end_ret=+0.20, start=start),
        }
        self.as_of = (start + timedelta(days=39)).isoformat()

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._series[ticker] if start <= b.time[:10] <= end]


def test_stat_arb_overweights_laggard_vs_spy():
    model = StatArbModel(lookback_days=20, min_bars=15, tilt=1.0, scale=0.10)
    data = _Prices()
    lag = model.predict("AAPL", data.as_of, data)
    lead = model.predict("MSFT", data.as_of, data)
    assert lag.value > lead.value
    assert lag.metadata["residual"] < 0
    assert lead.metadata["residual"] > 0
    assert lead.value == 0.0  # tilt=1, non-laggard → hard 0


def test_stat_arb_ew_floor_with_tilt():
    model = StatArbModel(lookback_days=20, min_bars=15, tilt=0.5, scale=0.10)
    data = _Prices()
    lead = model.predict("MSFT", data.as_of, data)
    assert lead.value == 0.5  # (1-tilt) + tilt*0


def test_stat_arb_caches_benchmark_return():
    model = StatArbModel(lookback_days=20, min_bars=15)
    data = _Prices()
    model.predict("AAPL", data.as_of, data)
    assert data.as_of in model._bench_cache
    cached = model._bench_cache[data.as_of]
    model.predict("MSFT", data.as_of, data)
    assert model._bench_cache[data.as_of] == cached


def test_stat_arb_abstains_without_bars():
    class Empty:
        def get_prices(self, *a, **k):
            return []

    model = StatArbModel(lookback_days=20, min_bars=15)
    sig = model.predict("AAPL", "2024-02-09", Empty())
    assert sig.value == 0.0
    assert sig.metadata.get("abstained") is True


def test_stat_arb_rejects_nonpositive_halflife():
    try:
        StatArbModel(halflife_days=0)
        assert False, "expected ValueError"
    except ValueError as e:
        assert "halflife" in str(e).lower()


def test_stat_arb_ewm_weights_recent_lag():
    """Late underperformance should rank higher under short EWM than simple."""

    def path(early_ret: float, late_ret: float) -> list[_Bar]:
        start = date(2024, 1, 1)
        bars: list[_Bar] = []
        px = 100.0
        n = 40
        # first half: early_ret total; second half: late_ret total
        for i in range(n):
            d = (start + timedelta(days=i)).isoformat()
            if i == n // 2 - 1:
                px = 100.0 * (1.0 + early_ret)
            elif i == n - 1:
                px = 100.0 * (1.0 + early_ret) * (1.0 + late_ret)
            bars.append(_Bar(d, px))
        return bars

    class Data:
        def __init__(self):
            start = date(2024, 1, 1)
            # SPY flat path so residual ≈ ticker return
            self._series = {
                "SPY": _dated_path(100.0, n=40, end_ret=0.0, start=start),
                # early rally then late crash → recent lag
                "LATE": path(+0.20, -0.25),
                # early crash then late rally → recent lead
                "EARLY": path(-0.25, +0.20),
            }
            self.as_of = (start + timedelta(days=39)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    data = Data()
    simple = StatArbModel(lookback_days=40, min_bars=15, tilt=1.0, scale=0.30)
    ewm = StatArbModel(
        lookback_days=40, min_bars=15, tilt=1.0, scale=0.30, halflife_days=5.0
    )
    # Under EWM, LATE's recent crash should produce a more negative residual
    # (stronger long) than EARLY's early crash that has since recovered.
    late_ewm = ewm.predict("LATE", data.as_of, data)
    early_ewm = ewm.predict("EARLY", data.as_of, data)
    assert late_ewm.value > early_ewm.value
    assert late_ewm.metadata["halflife_days"] == 5.0
    # Simple total returns over the full window are similar in magnitude;
    # EWM ranking should differ from simple when paths are front/back-loaded.
    late_simple = simple.predict("LATE", data.as_of, data)
    assert late_ewm.metadata["residual"] != late_simple.metadata["residual"]
