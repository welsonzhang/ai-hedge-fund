"""Print the current RSI champion snapshot from docs/rsi memory.

Educational only — never deploys or places trades.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ChampStatus:
    decision: str | None
    fund_return: str | None
    sharpe_dd: str | None
    walk_forward: str | None
    oos: str | None
    mandate: str | None
    mandate_exists: bool
    artifact: str | None
    mandate_params: dict[str, Any] | None = None


def _field(table: str, name: str) -> str | None:
    match = re.search(rf"\|\s*{re.escape(name)}\s*\|\s*(.*?)\s*\|", table)
    return match.group(1).strip() if match else None


def read_mandate_params(mandate_path: Path) -> dict[str, Any] | None:
    """Extract rebalance / blend / residual_momentum params from a champion YAML."""
    if not mandate_path.is_file():
        return None
    try:
        import yaml

        raw = yaml.safe_load(mandate_path.read_text()) or {}
    except Exception:
        return None
    out: dict[str, Any] = {
        "name": raw.get("name"),
        "rebalance": raw.get("rebalance"),
        "benchmark": raw.get("benchmark"),
    }
    strategies = raw.get("strategies") or []
    if strategies:
        sleeve = strategies[0] or {}
        blend = sleeve.get("blend") or {}
        out["blend_mode"] = blend.get("mode")
        if "top_k" in blend:
            out["top_k"] = blend.get("top_k")
        models = sleeve.get("models") or []
        if models:
            model = models[0] or {}
            out["model"] = model.get("name")
            params = model.get("params") or {}
            for key in ("lookback_days", "tilt", "scale", "halflife_days", "inv_vol_ref", "benchmark"):
                if key in params:
                    out[key] = params[key]
    return out


def read_champ_status(*, state_path: Path, mandate_path: Path) -> ChampStatus:
    text = state_path.read_text() if state_path.is_file() else ""
    accepted = ""
    if "## last_accepted" in text:
        accepted = text.split("## last_accepted", 1)[1].split("\n## ", 1)[0]
    return ChampStatus(
        decision=_field(accepted, "Decision"),
        fund_return=_field(accepted, "Fund return"),
        sharpe_dd=_field(accepted, "Sharpe / Max DD"),
        walk_forward=_field(accepted, "Walk-forward"),
        oos=_field(accepted, "CPCV OOS beat-SPY"),
        mandate=_field(accepted, "Mandate"),
        mandate_exists=mandate_path.is_file(),
        artifact=_field(accepted, "Artifact"),
        mandate_params=read_mandate_params(mandate_path),
    )


def format_champ_status(status: ChampStatus, mandate_path: Path) -> str:
    lines = [
        "RSI champion snapshot (educational; never deploys):",
        f"  decision: {status.decision or '—'}",
        f"  fund_return: {status.fund_return or '—'}",
        f"  sharpe_dd: {status.sharpe_dd or '—'}",
        f"  walk_forward: {status.walk_forward or '—'}",
        f"  oos: {status.oos or '—'}",
        f"  mandate: {status.mandate or '—'} ({'ok' if status.mandate_exists else 'MISSING'} @ {mandate_path})",
        f"  artifact: {status.artifact or '—'}",
    ]
    params = status.mandate_params or {}
    if params:
        bits = []
        for key in (
            "model",
            "lookback_days",
            "tilt",
            "scale",
            "halflife_days",
            "top_k",
            "rebalance",
            "benchmark",
        ):
            if key in params and params[key] is not None:
                bits.append(f"{key}={params[key]}")
        if bits:
            lines.append(f"  params: {', '.join(bits)}")
    return "\n".join(lines)


def champ_status_dict(status: ChampStatus) -> dict:
    return asdict(status)
