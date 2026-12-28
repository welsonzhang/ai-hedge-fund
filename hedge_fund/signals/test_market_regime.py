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
