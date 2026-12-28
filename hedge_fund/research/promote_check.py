"""Human-gated paper-promote checklist — never deploys or places trades.

Reads RSI memory + the live champion mandate and prints a go/no-go dry-run.
VISION: auto-promotion is human-approved by default.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class PromoteCheckItem:
    key: str
    ok: bool
    detail: str


@dataclass(frozen=True)
class PromoteCheckReport:
    items: list[PromoteCheckItem] = field(default_factory=list)
    ready: bool = False

    @property
    def blocking(self) -> list[PromoteCheckItem]:
        return [i for i in self.items if not i.ok]


def _field(table: str, name: str) -> str | None:
    match = re.search(rf"\|\s*{re.escape(name)}\s*\|\s*(.*?)\s*\|", table)
    return match.group(1).strip() if match else None


def run_promote_check(
    *,
    state_path: Path,
    mandate_path: Path,
    require_human: bool = True,
) -> PromoteCheckReport:
    """Build a dry-run promote checklist from RSI state + champion mandate."""
    items: list[PromoteCheckItem] = []
    text = state_path.read_text() if state_path.is_file() else ""
    accepted = ""
    if "## last_accepted" in text:
        accepted = text.split("## last_accepted", 1)[1].split("\n## ", 1)[0]

    decision = _field(accepted, "Decision") or ""
    fund = _field(accepted, "Fund return") or ""
    wf = _field(accepted, "Walk-forward") or ""
    oos = _field(accepted, "CPCV OOS beat-SPY") or ""
    mandate = _field(accepted, "Mandate") or ""

    flip_ok = "flip" in decision.lower()
    items.append(PromoteCheckItem("champion_flip", flip_ok, decision or "missing last_accepted Decision"))
    items.append(PromoteCheckItem("fund_return_recorded", bool(fund), fund or "missing Fund return"))
    items.append(PromoteCheckItem("walk_forward_recorded", "5/5" in wf or "5 / 5" in wf, wf or "missing Walk-forward"))
    items.append(PromoteCheckItem("oos_recorded", "10/10" in oos or "100%" in oos, oos or "missing CPCV OOS"))
    items.append(PromoteCheckItem("mandate_path_exists", mandate_path.is_file(), str(mandate_path)))

    if mandate_path.is_file():
        body = mandate_path.read_text()
        live = "live" in body.lower() and "broker" in body.lower()
        items.append(PromoteCheckItem("mandate_not_live_broker", not live, "no live broker stanza" if not live else "live broker mentioned"))
    else:
        items.append(PromoteCheckItem("mandate_not_live_broker", False, "mandate missing"))

    items.append(
        PromoteCheckItem(
            "human_approval_required",
            True if require_human else True,
            "VISION: human must approve paper promote — this command never deploys",
        )
    )
    # Never auto-ready: dry-run always leaves ready=False so callers cannot
    # treat this as a green light to deploy without a human.
    ready = False
    _ = all(i.ok for i in items)  # surface completeness without enabling auto-promote
    return PromoteCheckReport(items=items, ready=ready)


def format_promote_check(report: PromoteCheckReport) -> str:
    lines = ["Paper promote dry-run (never deploys; human-gated):"]
    for item in report.items:
        mark = "OK" if item.ok else "BLOCK"
        lines.append(f"  [{mark}] {item.key}: {item.detail}")
    lines.append("  result: NOT READY — await human approval (VISION)")
    return "\n".join(lines)
