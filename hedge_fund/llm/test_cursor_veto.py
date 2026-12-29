"""Cursor veto adapter — offline only; inject ``prompt_fn`` for agent calls."""

from __future__ import annotations

import json

import pytest

from hedge_fund.llm.cursor_veto import (
    NO_OP_VETO,
    VetoDecision,
    apply_veto,
    cursor_veto_decision,
    parse_veto_json,
)


def test_parse_veto_json_plain():
    text = json.dumps(
        {
            "veto_adds": ["NEW1"],
            "veto_drops": ["OLD1"],
            "replace": {"out": "OLD2", "in": "NEW2"},
        }
    )
    d = parse_veto_json(text)
    assert d == VetoDecision(
        ("NEW1",),
        ("OLD1",),
        ("OLD2", "NEW2"),
    )


def test_parse_veto_json_markdown_fence():
    text = """Here is the decision:
```json
{"veto_adds": [], "veto_drops": ["X"], "replace": null}
```
"""
    d = parse_veto_json(text)
    assert d == VetoDecision((), ("X",), None)


def test_parse_veto_json_invalid_returns_no_op():
    assert parse_veto_json("not json at all") == NO_OP_VETO
    assert parse_veto_json('{"veto_adds": "oops"}') == NO_OP_VETO


def test_apply_veto_veto_adds_blocks_new_names():
    accepted = ["A", "B"]
    proposed = ["A", "B", "C", "D"]
    decision = VetoDecision(("C",), (), None)
    assert apply_veto(accepted, proposed, decision=decision) == ["A", "B", "D"]


def test_apply_veto_veto_drops_keeps_holdings():
    accepted = ["A", "B", "LEGACY"]
    proposed = ["A", "B", "C"]
    decision = VetoDecision((), ("LEGACY",), None)
    assert apply_veto(accepted, proposed, decision=decision) == ["A", "B", "C", "LEGACY"]


def test_apply_veto_replace_among_proposed():
    accepted = ["A", "B"]
    proposed = ["A", "B", "C"]
    decision = VetoDecision((), (), ("B", "C"))
    assert apply_veto(accepted, proposed, decision=decision) == ["A", "C"]


def test_apply_veto_replace_ignored_when_in_not_in_proposed():
    accepted = ["A", "B"]
    proposed = ["A", "B", "C"]
    decision = VetoDecision((), (), ("B", "OUTSIDER"))
    assert apply_veto(accepted, proposed, decision=decision) == ["A", "B", "C"]
    # Legacy holding is in accepted ∪ proposed but not this quarter's proposed.
    accepted = ["A", "B", "LEGACY"]
    proposed = ["A", "C"]
    decision = VetoDecision((), (), ("A", "LEGACY"))
    assert apply_veto(accepted, proposed, decision=decision) == ["A", "C"]


def test_cursor_veto_decision_no_key_no_op(monkeypatch):
    monkeypatch.delenv("CURSOR_API_KEY", raising=False)
    monkeypatch.delenv("HEDGE_FUND_QUALITY_LLM", raising=False)
    assert cursor_veto_decision(["A"], ["B"]) == NO_OP_VETO


def test_cursor_veto_decision_uses_prompt_fn():
    payload = {
        "veto_adds": ["X"],
        "veto_drops": [],
        "replace": None,
    }

    def fake_prompt(prompt: str) -> str:
        assert '"A"' in prompt and '"X"' in prompt
        return json.dumps(payload)

    d = cursor_veto_decision(
        ["A"],
        ["A", "X"],
        candidate_metrics={"X": {"roe": 0.2}},
        date="2024-06-30",
        prompt_fn=fake_prompt,
    )
    assert d == VetoDecision(("X",), (), None)


def test_cursor_veto_decision_prompt_failure_no_op():
    def boom(_: str) -> str:
        raise RuntimeError("agent down")

    assert (
        cursor_veto_decision(["A"], ["B"], prompt_fn=boom)
        == NO_OP_VETO
    )


def test_cursor_veto_decision_skips_agent_without_quality_llm_flag(monkeypatch):
    monkeypatch.setenv("CURSOR_API_KEY", "test-key")
    monkeypatch.setenv("HEDGE_FUND_QUALITY_LLM", "off")
    assert cursor_veto_decision(["A"], ["B"]) == NO_OP_VETO


def test_cursor_veto_decision_cursor_env_is_case_insensitive(monkeypatch):
    monkeypatch.setenv("CURSOR_API_KEY", "test-key")
    monkeypatch.setenv("HEDGE_FUND_QUALITY_LLM", "CuRsOr")
    payload = json.dumps({"veto_adds": ["X"], "veto_drops": [], "replace": None})
    monkeypatch.setattr(
        "hedge_fund.llm.cursor_veto._default_agent_prompt",
        lambda prompt, *, model: payload,
    )
    assert cursor_veto_decision(["A"], ["A", "X"]) == VetoDecision(("X",), (), None)
