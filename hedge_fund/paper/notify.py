"""Optional webhook notifications for paper-fund control events.

Set ``HEDGE_FUND_NOTIFY_WEBHOOK`` to a URL that accepts POST JSON. When unset,
``notify`` is a no-op. Failures are returned as strings so callers can log
them without breaking halt/resume.

``HEDGE_FUND_NOTIFY_FORMAT`` selects the payload shape:

- ``raw`` (default) — ``{event, ...fields}``
- ``slack`` — ``{text: "…"}`` Incoming Webhook text
- ``discord`` — ``{content: "…"}`` Discord webhook content
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

_ENV = "HEDGE_FUND_NOTIFY_WEBHOOK"
_TICK_ENV = "HEDGE_FUND_NOTIFY_ON_TICK"
_FORMAT_ENV = "HEDGE_FUND_NOTIFY_FORMAT"
_TIMEOUT_S = 5.0


def webhook_url() -> str | None:
    url = (os.environ.get(_ENV) or "").strip()
    return url or None


def notify_on_tick_enabled() -> bool:
    """Successful-tick digests are opt-in (halt/fail/gap always post when webhook set)."""
    return (os.environ.get(_TICK_ENV) or "").strip().lower() in {"1", "true", "yes", "on"}


def notify_format() -> str:
    raw = (os.environ.get(_FORMAT_ENV) or "raw").strip().lower()
    if raw in {"raw", "slack", "discord"}:
        return raw
    return "raw"


def format_message(event: str, **fields: Any) -> str:
    """Human-readable one-liner for Slack/Discord content fields."""
    fund = fields.get("fund") or fields.get("name") or "?"
    parts = [f"aihf [{event}] {fund}"]
    for key in ("session", "reason", "error", "nav", "due_session", "bars_skipped"):
        if key in fields and fields[key] is not None:
            val = fields[key]
            if key == "nav" and isinstance(val, (int, float)):
                parts.append(f"nav={val:,.0f}")
            else:
                parts.append(f"{key}={val}")
    return " · ".join(parts)


def build_payload(event: str, **fields: Any) -> dict[str, Any]:
    fmt = notify_format()
    if fmt == "slack":
        return {"text": format_message(event, **fields)}
    if fmt == "discord":
        return {"content": format_message(event, **fields)}
    return {"event": event, **fields}


def notify(event: str, **fields: Any) -> str | None:
    """POST a formatted payload to the configured webhook.

    Returns ``None`` on success / no webhook, or an error string on failure.
    """
    url = webhook_url()
    if url is None:
        return None
    body = json.dumps(build_payload(event, **fields), default=str).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "aihf-paper-notify/1"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=_TIMEOUT_S) as resp:
            if getattr(resp, "status", 200) >= 400:
                return f"webhook HTTP {resp.status}"
    except urllib.error.HTTPError as exc:
        return f"webhook HTTP {exc.code}"
    except urllib.error.URLError as exc:
        return f"webhook unreachable: {exc.reason}"
    except TimeoutError:
        return "webhook timeout"
    except OSError as exc:
        return f"webhook error: {exc}"
    return None


def notify_logged(ledger: Any, event: str, **fields: Any) -> None:
    """Notify and, on failure, append a ``notify_error`` ledger event (never raises)."""
    err = notify(event, fund=getattr(ledger, "directory", None) and ledger.directory.name, **fields)
    if err:
        ledger.log_event("notify_error", event=event, error=err)
