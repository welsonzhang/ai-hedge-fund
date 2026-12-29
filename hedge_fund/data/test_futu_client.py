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
        assert kwargs.get("num") == 50
        assert kwargs.get("financial_type") == "ANNUAL"
        return 0, {**FIXTURE, "next_key": -1}  # RET_OK

    client._quote = lambda: type("Q", (), {"get_financials_statements": fake_statements})()
    client._last_financials_call = 0.0
    rows = FutuClient.get_financial_metrics(client, "AAPL", "2024-12-01", period="annual", limit=5)
    assert rows and rows[0].ticker == "AAPL"


def test_futu_financials_retries_on_opend_rate_limit(monkeypatch):
    client = FutuClient.__new__(FutuClient)
    client._ctx = object()
    client._host, client._port = "127.0.0.1", 11111
    client.meter = None
    client._financials = {}
    client._last_financials_call = 0.0
    calls = {"n": 0}

    def fake_statements(_ctx, code, **kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            return -1, "获取财务报表频率太高，请求失败，每30秒最多30次。"
        return 0, {**FIXTURE, "next_key": -1}

    sleeps = []
    monkeypatch.setattr("hedge_fund.data.futu_client.time.sleep", sleeps.append)
    client._quote = lambda: type("Q", (), {"get_financials_statements": fake_statements})()
    rows = FutuClient.get_financial_metrics(client, "AAPL", "2024-12-01", period="annual", limit=5)
    assert rows and rows[0].ticker == "AAPL"
    assert calls["n"] == 2
    assert 32 in sleeps
