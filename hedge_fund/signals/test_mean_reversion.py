"""Mean-reversion model uses prices only."""

from hedge_fund.data.models import Price
from hedge_fund.signals.mean_reversion import MeanReversionModel


class _Prices:
    def __init__(self, closes):
        self._closes = closes

    def get_prices(self, ticker, start, end, **kwargs):
        return [
            Price(open=c, close=c, high=c, low=c, volume=1, time=d)
            for d, c in self._closes
            if start <= d <= end
        ]


def test_mean_reversion_long_after_selloff():
    days = [(f"2024-01-{i:02d}", 130 - i) for i in range(1, 31)]
    signal = MeanReversionModel(lookback_days=10, min_bars=5).predict("AAPL", "2024-01-30", _Prices(days))
    assert signal.value > 0.5  # tilt=0.5 + hard > 0
    assert signal.metadata["lookback_return"] < 0
    assert signal.metadata["hard"] > 0
    assert MeanReversionModel.investment_approach == "long_only"


def test_mean_reversion_ew_floor_after_rally():
    days = [(f"2024-01-{i:02d}", 100 + i) for i in range(1, 31)]
    signal = MeanReversionModel(lookback_days=10, min_bars=5).predict("AAPL", "2024-01-30", _Prices(days))
    assert signal.value == 0.5  # winners keep EW floor only
    assert signal.metadata["hard"] == 0.0


def test_mean_reversion_pure_tilt_zeros_winners():
    days = [(f"2024-01-{i:02d}", 100 + i) for i in range(1, 31)]
    signal = MeanReversionModel(lookback_days=10, min_bars=5, tilt=1.0).predict(
        "AAPL", "2024-01-30", _Prices(days)
    )
    assert signal.value == 0.0


def test_mean_reversion_abstains_without_history():
    signal = MeanReversionModel().predict("AAPL", "2024-01-30", _Prices([]))
    assert signal.value == 0.0
    assert signal.metadata.get("abstained") is True


def test_mean_reversion_rejects_nonpositive_halflife():
    import pytest

    with pytest.raises(ValueError, match="halflife"):
        MeanReversionModel(halflife_days=0)


def test_mean_reversion_ewm_sets_metadata():
    days = [(f"2024-01-{i:02d}", 130 - i) for i in range(1, 31)]
    signal = MeanReversionModel(lookback_days=10, min_bars=5, halflife_days=3).predict(
        "AAPL", "2024-01-30", _Prices(days)
    )
    assert signal.metadata["halflife_days"] == 3
    assert signal.metadata["lookback_return"] < 0
    assert signal.value > 0.5
