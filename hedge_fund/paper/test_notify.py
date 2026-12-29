"""Webhook notify helpers."""

import json

import pytest

from hedge_fund.paper import notify


def test_notify_noop_without_env(monkeypatch):
    monkeypatch.delenv("HEDGE_FUND_NOTIFY_WEBHOOK", raising=False)
    assert notify.webhook_url() is None
    assert notify.notify("halt", reason="x") is None


def test_notify_posts_json(monkeypatch):
    seen = {}

    class Resp:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout=None):
        seen["url"] = req.full_url
        seen["body"] = json.loads(req.data.decode())
        seen["timeout"] = timeout
        return Resp()

    monkeypatch.setenv("HEDGE_FUND_NOTIFY_WEBHOOK", "https://example.test/hook")
    monkeypatch.delenv("HEDGE_FUND_NOTIFY_FORMAT", raising=False)
    monkeypatch.setattr(notify.urllib.request, "urlopen", fake_urlopen)
    assert notify.notify("halt", fund="alpha", reason="review") is None
    assert seen["url"] == "https://example.test/hook"
    assert seen["body"] == {"event": "halt", "fund": "alpha", "reason": "review"}
    assert seen["timeout"] == pytest.approx(5.0)


def test_notify_slack_and_discord_formats(monkeypatch):
    seen = {}

    class Resp:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout=None):
        seen["body"] = json.loads(req.data.decode())
        return Resp()

    monkeypatch.setenv("HEDGE_FUND_NOTIFY_WEBHOOK", "https://example.test/hook")
    monkeypatch.setattr(notify.urllib.request, "urlopen", fake_urlopen)

    monkeypatch.setenv("HEDGE_FUND_NOTIFY_FORMAT", "slack")
    notify.notify("halt", fund="alpha", reason="review")
    assert "text" in seen["body"]
    assert "halt" in seen["body"]["text"] and "alpha" in seen["body"]["text"]

    monkeypatch.setenv("HEDGE_FUND_NOTIFY_FORMAT", "discord")
    notify.notify("tick", fund="alpha", session="2024-06-05", nav=1_050_000.0)
    assert "content" in seen["body"]
    assert "1,050,000" in seen["body"]["content"]


def test_notify_returns_error_string(monkeypatch):
    def boom(req, timeout=None):
        raise notify.urllib.error.URLError("down")

    monkeypatch.setenv("HEDGE_FUND_NOTIFY_WEBHOOK", "https://example.test/hook")
    monkeypatch.setattr(notify.urllib.request, "urlopen", boom)
    err = notify.notify("resume", fund="alpha")
    assert err is not None and "unreachable" in err


def test_notify_logged_records_errors(monkeypatch, tmp_path):
    from hedge_fund.paper.ledger import Ledger

    ledger = Ledger(tmp_path / "alpha")
    ledger.init()

    def boom(req, timeout=None):
        raise notify.urllib.error.URLError("down")

    monkeypatch.setenv("HEDGE_FUND_NOTIFY_WEBHOOK", "https://example.test/hook")
    monkeypatch.setattr(notify.urllib.request, "urlopen", boom)
    notify.notify_logged(ledger, "gap", bars_skipped=2)
    kinds = [e["kind"] for e in ledger.events()]
    assert kinds == ["notify_error"]
    assert ledger.events()[0]["event"] == "gap"


def test_successful_tick_digest_is_opt_in(monkeypatch, tmp_path):
    from datetime import datetime

    from hedge_fund.backtesting.test_fund import FakeAnalyst, FakeDataClient, SERIES
    from hedge_fund.data import sessions
    from hedge_fund.fund import Fund, FundSpec
    from hedge_fund.paper import deploy, tick
    from hedge_fund.signals import ALPHA_MODEL_REGISTRY

    monkeypatch.setitem(ALPHA_MODEL_REGISTRY, "a", FakeAnalyst)

    def set_today(day: str, hour: int = 12):
        y, m, d = map(int, day.split("-"))

        class Clock:
            @staticmethod
            def now(tz):
                return datetime(y, m, d, hour, tzinfo=tz)

        monkeypatch.setattr(sessions, "datetime", Clock)

    seen: list[str] = []

    def capture(event, **fields):
        seen.append(event)
        return None

    monkeypatch.setattr(notify, "notify", capture)
    monkeypatch.setenv("HEDGE_FUND_NOTIFY_WEBHOOK", "https://example.test/hook")

    spec = FundSpec(
        schema_version=2,
        name="solo",
        strategies=[{"name": "s", "models": [{"name": "a"}], "blend": {"mode": "long_only"}}],
        risk={"max_position_pct": 0.25, "max_gross_exposure": 1},
    )
    set_today("2024-06-05")
    directory = deploy("alpha", spec, ["AAPL"], root=tmp_path)

    def build(s):
        return Fund(s, models={"s": [FakeAnalyst("a", {"AAPL": 0.8})]})

    monkeypatch.delenv("HEDGE_FUND_NOTIFY_ON_TICK", raising=False)
    tick(directory, FakeDataClient(SERIES), build_fund=build)
    assert seen == []

    monkeypatch.setenv("HEDGE_FUND_NOTIFY_ON_TICK", "1")
    set_today("2024-06-06")
    tick(directory, FakeDataClient(SERIES), build_fund=build)
    assert seen == ["tick"]


def test_tick_failed_notifies_before_halt(monkeypatch, tmp_path):
    """A failed tick fires tick_failed then halt webhooks (soft, opt-in)."""
    from datetime import datetime

    from hedge_fund.backtesting.test_fund import FakeAnalyst, FakeDataClient, SERIES
    from hedge_fund.data import sessions
    from hedge_fund.fund import Fund, FundSpec
    from hedge_fund.paper import deploy, tick
    from hedge_fund.signals import ALPHA_MODEL_REGISTRY

    monkeypatch.setitem(ALPHA_MODEL_REGISTRY, "a", FakeAnalyst)

    def set_today(day: str, hour: int = 12):
        y, m, d = map(int, day.split("-"))

        class Clock:
            @staticmethod
            def now(tz):
                return datetime(y, m, d, hour, tzinfo=tz)

        monkeypatch.setattr(sessions, "datetime", Clock)

    seen: list[str] = []

    def capture(event, **fields):
        seen.append(event)
        return None

    monkeypatch.setattr(notify, "notify", capture)

    spec = FundSpec(
        schema_version=2,
        name="solo",
        strategies=[{"name": "s", "models": [{"name": "a"}], "blend": {"mode": "long_only"}}],
        risk={"max_position_pct": 0.25, "max_gross_exposure": 1},
    )
    set_today("2024-06-05")
    directory = deploy("alpha", spec, ["AAPL"], root=tmp_path)

    def build(s):
        return Fund(s, models={"s": [FakeAnalyst("a", {"AAPL": 0.8})]})

    tick(directory, FakeDataClient(SERIES), build_fund=build)
    set_today("2024-06-06")
    series = {t: dict(v) for t, v in SERIES.items()}
    del series["AAPL"]["2024-06-05"]
    with pytest.raises(ValueError):
        tick(directory, FakeDataClient(series), build_fund=build)
    assert seen == ["tick_failed", "halt"]
