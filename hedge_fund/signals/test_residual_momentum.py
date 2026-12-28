"""Unit tests for ResidualMomentumModel."""

from __future__ import annotations

from datetime import date, timedelta

from hedge_fund.signals.residual_momentum import ResidualMomentumModel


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
    def __init__(self) -> None:
        start = date(2024, 1, 1)
        self._series = {
            "SPY": _dated_path(100.0, n=130, end_ret=+0.10, start=start),
            "AAPL": _dated_path(100.0, n=130, end_ret=-0.05, start=start),  # lag
            "MSFT": _dated_path(100.0, n=130, end_ret=+0.30, start=start),  # lead
        }
        self.as_of = (start + timedelta(days=129)).isoformat()

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._series[ticker] if start <= b.time[:10] <= end]


def test_residual_momentum_overweights_leader_vs_spy():
    model = ResidualMomentumModel(lookback_days=120, min_bars=40, tilt=1.0, scale=0.20)
    data = _Prices()
    lead = model.predict("MSFT", data.as_of, data)
    lag = model.predict("AAPL", data.as_of, data)
    assert lead.value > lag.value
    assert lead.metadata["residual"] > 0
    assert lag.value == 0.0


def test_residual_momentum_ew_floor():
    model = ResidualMomentumModel(lookback_days=120, min_bars=40, tilt=0.5, scale=0.20)
    data = _Prices()
    lag = model.predict("AAPL", data.as_of, data)
    assert lag.value == 0.5


def test_residual_momentum_abstains_without_bars():
    class Empty:
        def get_prices(self, *a, **k):
            return []

    model = ResidualMomentumModel(lookback_days=120, min_bars=40)
    sig = model.predict("AAPL", "2024-05-01", Empty())
    assert sig.metadata.get("abstained") is True
