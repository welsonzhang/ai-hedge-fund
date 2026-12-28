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
    monkeypatch.setattr(notify.urllib.request, "urlopen", fake_urlopen)
    assert notify.notify("halt", fund="alpha", reason="review") is None
    assert seen["url"] == "https://example.test/hook"
    assert seen["body"] == {"event": "halt", "fund": "alpha", "reason": "review"}
    assert seen["timeout"] == pytest.approx(5.0)


def test_notify_returns_error_string(monkeypatch):
    def boom(req, timeout=None):
        raise notify.urllib.error.URLError("down")

    monkeypatch.setenv("HEDGE_FUND_NOTIFY_WEBHOOK", "https://example.test/hook")
    monkeypatch.setattr(notify.urllib.request, "urlopen", boom)
    err = notify.notify("resume", fund="alpha")
    assert err is not None and "unreachable" in err
