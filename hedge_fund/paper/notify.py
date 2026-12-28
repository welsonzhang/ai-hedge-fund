"""Optional webhook notifications for paper-fund control events.

Set ``HEDGE_FUND_NOTIFY_WEBHOOK`` to a URL that accepts POST JSON. When unset,
``notify`` is a no-op. Failures are returned as strings so callers can log
them without breaking halt/resume.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

_ENV = "HEDGE_FUND_NOTIFY_WEBHOOK"
_TICK_ENV = "HEDGE_FUND_NOTIFY_ON_TICK"
_TIMEOUT_S = 5.0


def webhook_url() -> str | None:
    url = (os.environ.get(_ENV) or "").strip()
    return url or None


def notify_on_tick_enabled() -> bool:
    """Successful-tick digests are opt-in (halt/fail/gap always post when webhook set)."""
    return (os.environ.get(_TICK_ENV) or "").strip().lower() in {"1", "true", "yes", "on"}


def notify(event: str, **fields: Any) -> str | None:
    """POST ``{event, ...fields}`` to the configured webhook.

    Returns ``None`` on success / no webhook, or an error string on failure.
    """
    url = webhook_url()
    if url is None:
        return None
    body = json.dumps({"event": event, **fields}, default=str).encode("utf-8")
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
