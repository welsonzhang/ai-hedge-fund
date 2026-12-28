"""Market-regime model uses benchmark prices only."""

from datetime import date, timedelta

from hedge_fund.data.models import Price
from hedge_fund.signals.market_regime import MarketRegimeModel


class _Prices:
    def __init__(self, closes_by_ticker):
        self._closes = closes_by_ticker

    def get_prices(self, ticker, start, end, **kwargs):
        return [
            Price(open=c, close=c, high=c, low=c, volume=1, time=d)
            for d, c in self._closes.get(ticker, [])
            if start <= d <= end
        ]


def _spy_days(up: bool) -> dict:
    start = date(2024, 1, 1)
    days = []
    for i in range(60):
        d = start + timedelta(days=i)
        px = 100 + i if up else 160 - i
        days.append((d.isoformat(), float(px)))
    return {"SPY": days, "AAPL": days, "MSFT": days}


def test_market_regime_risk_on_after_rally():
    model = MarketRegimeModel(lookback_days=20, min_bars=10)
    sig = model.predict("AAPL", "2024-02-20", _Prices(_spy_days(True)))
    assert sig.value == 1.0
    assert sig.metadata["risk_on"] is True


def test_market_regime_risk_off_after_selloff():
    model = MarketRegimeModel(lookback_days=20, min_bars=10)
    sig = model.predict("AAPL", "2024-02-20", _Prices(_spy_days(False)))
    assert sig.value == 0.0
    assert sig.metadata["risk_on"] is False


def test_market_regime_optional_risk_off_floor():
    model = MarketRegimeModel(lookback_days=20, min_bars=10, risk_off_conviction=0.25)
    sig = model.predict("AAPL", "2024-02-20", _Prices(_spy_days(False)))
    assert sig.value == 0.25


def test_market_regime_caches_per_date():
    model = MarketRegimeModel(lookback_days=20, min_bars=10)
    data = _Prices(_spy_days(True))
    a = model.predict("AAPL", "2024-02-20", data)
    b = model.predict("MSFT", "2024-02-20", data)
    assert a.value == b.value == 1.0


def _spy_volatile_up() -> dict:
    """Uptrend with huge day-to-day swings (realized vol >> calm path)."""
    start = date(2024, 1, 1)
    days = []
    px = 100.0
    for i in range(60):
        d = start + timedelta(days=i)
        # Alternate ±8% while drifting up — annualized vol is large.
        px *= 1.08 if i % 2 == 0 else 0.95
        days.append((d.isoformat(), float(px)))
    return {"SPY": days, "AAPL": days}


def test_market_regime_vol_cap_forces_risk_off_despite_uptrend():
    model = MarketRegimeModel(
        lookback_days=20, min_bars=10, vol_lookback_days=20, max_realized_vol=0.15,
    )
    sig = model.predict("AAPL", "2024-02-20", _Prices(_spy_volatile_up()))
    assert sig.metadata["trend_on"] is True
    assert sig.metadata["vol_ok"] is False
    assert sig.value == 0.0


def test_market_regime_vol_params_must_be_paired():
    import pytest

    with pytest.raises(ValueError, match="together"):
        MarketRegimeModel(vol_lookback_days=20)


def test_market_regime_confirm_days_still_risk_on_in_sustained_rally():
    model = MarketRegimeModel(lookback_days=20, min_bars=10, confirm_days=3)
    sig = model.predict("AAPL", "2024-02-20", _Prices(_spy_days(True)))
    assert sig.value == 1.0
    assert sig.metadata["confirm_days"] == 3
    assert sig.metadata["confirm_flags"] == [True, True, True]


def test_market_regime_rejects_bad_confirm_days():
    import pytest

    with pytest.raises(ValueError, match="confirm_days"):
        MarketRegimeModel(confirm_days=0)

