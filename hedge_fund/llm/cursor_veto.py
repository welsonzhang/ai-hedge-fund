"""Cursor Agent veto/replace adapter for quality-hold rebalances."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

_DEFAULT_MODEL = "composer-2.5"
_QUALITY_LLM_ENV = "HEDGE_FUND_QUALITY_LLM"
_CURSOR_KEY_ENV = "CURSOR_API_KEY"

_JSON_FENCE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL | re.IGNORECASE)


def quality_llm_is_cursor() -> bool:
    """True when ``HEDGE_FUND_QUALITY_LLM=cursor`` (any case)."""
    return os.environ.get(_QUALITY_LLM_ENV, "").strip().lower() == "cursor"


@dataclass(frozen=True)
class VetoDecision:
    veto_adds: tuple[str, ...]
    veto_drops: tuple[str, ...]
    replace: tuple[str, str] | None  # (out, in)


NO_OP_VETO = VetoDecision((), (), None)


def _extract_json_blob(text: str) -> str | None:
    text = text.strip()
    fence = _JSON_FENCE.search(text)
    if fence:
        return fence.group(1).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        return text[start : end + 1]
    return None


def _as_str_tuple(value: Any) -> tuple[str, ...] | None:
    if value is None:
        return ()
    if not isinstance(value, list):
        return None
    out: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item:
            return None
        out.append(item)
    return tuple(out)


def _parse_replace(value: Any) -> tuple[str, str] | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        return None
    out = value.get("out")
    inn = value.get("in")
    if not isinstance(out, str) or not out:
        return None
    if not isinstance(inn, str) or not inn:
        return None
    return (out, inn)


def parse_veto_json(text: str) -> VetoDecision:
    """Parse agent JSON; invalid or missing fields → no-op decision."""
    blob = _extract_json_blob(text)
    if not blob:
        return NO_OP_VETO
    try:
        data = json.loads(blob)
    except json.JSONDecodeError:
        return NO_OP_VETO
    if not isinstance(data, dict):
        return NO_OP_VETO

    veto_adds = _as_str_tuple(data.get("veto_adds", []))
    veto_drops = _as_str_tuple(data.get("veto_drops", []))
    if veto_adds is None or veto_drops is None:
        return NO_OP_VETO
    replace = _parse_replace(data.get("replace"))
    if "replace" in data and data.get("replace") is not None and replace is None:
        return NO_OP_VETO
    return VetoDecision(veto_adds, veto_drops, replace)


def apply_veto(
    accepted: list[str],
    proposed: list[str],
    *,
    decision: VetoDecision,
) -> list[str]:
    """Merge holdings with veto/replace; replace ``in`` must be in *proposed*."""
    accepted_set = set(accepted)
    proposed_set = set(proposed)

    veto_adds = set(decision.veto_adds)
    veto_drops = set(decision.veto_drops)

    result: list[str] = []
    for ticker in proposed:
        if ticker in accepted_set:
            result.append(ticker)
        elif ticker not in veto_adds:
            result.append(ticker)

    for ticker in accepted:
        if ticker not in proposed_set and ticker in veto_drops:
            result.append(ticker)

    if decision.replace is not None:
        out, inn = decision.replace
        if inn in proposed_set:
            if out in result:
                result = [inn if x == out else x for x in result]
            seen: set[str] = set()
            deduped: list[str] = []
            for ticker in result:
                if ticker not in seen:
                    seen.add(ticker)
                    deduped.append(ticker)
            result = deduped

    return result


def _build_veto_prompt(
    accepted: list[str],
    proposed: list[str],
    *,
    candidate_metrics: dict[str, Any] | None,
    date: str | None,
    model: str,
) -> str:
    adds = [t for t in proposed if t not in set(accepted)]
    drops = [t for t in accepted if t not in set(proposed)]
    metrics_json = json.dumps(candidate_metrics or {}, sort_keys=True)
    schema = (
        '{"veto_adds": ["TICKER"], "veto_drops": ["TICKER"], '
        '"replace": {"out": "TICKER", "in": "TICKER"} | null}'
    )
    return (
        f"You are reviewing a quarterly quality long-hold rebalance ({model}).\n"
        f"As-of date: {date or 'unknown'}\n"
        f"Current holdings: {json.dumps(accepted)}\n"
        f"Proposed top-N: {json.dumps(proposed)}\n"
        f"Proposed adds: {json.dumps(adds)}\n"
        f"Proposed drops: {json.dumps(drops)}\n"
        f"Candidate metrics (JSON): {metrics_json}\n\n"
        "You may only veto adds/drops among current holdings and proposed names. "
        "replace.in must be a name already in the proposed (this-quarter rule-passer) list. "
        "Do not admit tickers the screener rejected.\n"
        f"Reply with JSON only matching: {schema}\n"
    )


def _default_agent_prompt(prompt: str, *, model: str) -> str:
    from cursor_sdk import Agent  # soft dependency

    agent = Agent(model=model)
    response = agent.prompt(prompt)
    if isinstance(response, str):
        return response
    return str(response)


def cursor_veto_decision(
    accepted: list[str],
    proposed: list[str],
    *,
    candidate_metrics: dict[str, Any] | None = None,
    date: str | None = None,
    model: str = _DEFAULT_MODEL,
    prompt_fn: Callable[[str], str] | None = None,
) -> VetoDecision:
    """LLM veto step; missing key, import failure, or errors → rules-only no-op."""
    if prompt_fn is None:
        if not quality_llm_is_cursor():
            return NO_OP_VETO
        if not os.environ.get(_CURSOR_KEY_ENV):
            return NO_OP_VETO

        def prompt_fn(inner_prompt: str) -> str:
            return _default_agent_prompt(inner_prompt, model=model)

    prompt = _build_veto_prompt(
        accepted,
        proposed,
        candidate_metrics=candidate_metrics,
        date=date,
        model=model,
    )
    try:
        raw = prompt_fn(prompt)
    except Exception:
        return NO_OP_VETO
    try:
        return parse_veto_json(raw)
    except Exception:
        return NO_OP_VETO