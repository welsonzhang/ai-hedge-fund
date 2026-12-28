"""Futu ticker mapping and empty fundamentals contract."""

from hedge_fund.data.futu_client import FutuClient, from_futu_code, to_futu_code


def test_to_futu_code_prefixes_us_tickers():
    assert to_futu_code("AAPL") == "US.AAPL"
    assert to_futu_code("spy") == "US.SPY"
    assert to_futu_code("US.QQQ") == "US.QQQ"
    assert to_futu_code("HK.00700") == "HK.00700"


def test_from_futu_code_strips_us():
    assert from_futu_code("US.AAPL") == "AAPL"
    assert from_futu_code("HK.00700") == "HK.00700"


def test_unsupported_fundamentals_are_empty_not_raised():
    client = FutuClient.__new__(FutuClient)
    assert client.get_financial_metrics("AAPL", "2024-01-01") == []
    assert client.get_earnings_history("AAPL") == []
    assert client.get_news("AAPL", "2024-01-01") == []
    assert client.screen("2024-01-01", []) == []
