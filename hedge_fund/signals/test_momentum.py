"""Momentum model uses prices only."""

from hedge_fund.data.models import Price
from hedge_fund.signals.momentum import MomentumModel


class _Prices:
    def __init__(self, closes):
        self._closes = closes  # list[(day, close)]

    def get_prices(self, ticker, start, end, **kwargs):
        return [
            Price(open=c, close=c, high=c, low=c, volume=1, time=d)
            for d, c in self._closes
            if start <= d <= end
        ]


def test_momentum_long_after_rally():
    days = [(f"2024-01-{i:02d}", 100 + i) for i in range(1, 31)]
    signal = MomentumModel(lookback_days=10, min_bars=5).predict("AAPL", "2024-01-30", _Prices(days))
    assert signal.value > 0
    assert not signal.metadata.get("abstained")


def test_momentum_ew_floor_after_selloff():
    days = [(f"2024-01-{i:02d}", 130 - i) for i in range(1, 31)]
    signal = MomentumModel(lookback_days=10, min_bars=5).predict("AAPL", "2024-01-30", _Prices(days))
    assert signal.value == 0.5  # default tilt=0.5 → losers keep EW floor
    assert signal.metadata["lookback_return"] < 0
    assert signal.metadata["hard"] == 0.0
    assert MomentumModel.investment_approach == "long_only"


def test_momentum_pure_hard_winner_tilt():
    days = [(f"2024-01-{i:02d}", 130 - i) for i in range(1, 31)]
    signal = MomentumModel(lookback_days=10, min_bars=5, tilt=1.0).predict("AAPL", "2024-01-30", _Prices(days))
    assert signal.value == 0.0


def test_momentum_abstains_without_history():
    signal = MomentumModel().predict("AAPL", "2024-01-30", _Prices([]))
    assert signal.value == 0.0
    assert signal.metadata.get("abstained") is True


def test_momentum_halflife_rejects_non_positive():
    import pytest

    with pytest.raises(ValueError, match="halflife"):
        MomentumModel(halflife_days=0)


def test_momentum_scale_rejects_non_positive():
    import pytest

    with pytest.raises(ValueError, match="scale"):
        MomentumModel(scale=0)


def test_momentum_ewm_differs_from_simple_on_late_rally():
    """Recent-heavy EWM should overweight a late rally vs simple total return."""
    # Flat then spike: simple return matches EWM path length but EWM weights the spike more.
    days = [(f"2024-01-{i:02d}", 100.0) for i in range(1, 29)]
    days.append(("2024-01-29", 100.0))
    days.append(("2024-01-30", 130.0))
    simple = MomentumModel(lookback_days=10, min_bars=5, tilt=1.0).predict(
        "AAPL", "2024-01-30", _Prices(days)
    )
    ewm = MomentumModel(lookback_days=10, min_bars=5, tilt=1.0, halflife_days=3).predict(
        "AAPL", "2024-01-30", _Prices(days)
    )
    assert ewm.metadata["lookback_return"] > simple.metadata["lookback_return"]
    assert ewm.metadata["halflife_days"] == 3
    assert ewm.value >= simple.value
