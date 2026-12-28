"""Futu ticker mapping and empty fundamentals contract."""

from hedge_fund.data.futu_client import FutuClient, from_futu_code, to_futu_code
from hedge_fund.data.test_futu_financials import FIXTURE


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
    assert client.get_earnings_history("AAPL") == []
    assert client.get_news("AAPL", "2024-01-01") == []
    assert client.screen("2024-01-01", []) == []


def test_futu_get_financial_metrics_maps_statements(monkeypatch):
    client = FutuClient.__new__(FutuClient)
    client._ctx = object()
    client._host, client._port = "127.0.0.1", 11111
    client.meter = None
    client._financials = {}

    def fake_statements(_ctx, code, **kwargs):
        assert code == "US.AAPL"
        return 0, FIXTURE  # RET_OK

    client._quote = lambda: type("Q", (), {"get_financials_statements": fake_statements})()
    rows = FutuClient.get_financial_metrics(client, "AAPL", "2024-12-01", period="annual", limit=5)
    assert rows and rows[0].ticker == "AAPL"
