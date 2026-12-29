"""Rank recent RSI research trial artifacts by fund return.

Educational only — never deploys or places trades.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class ScoreboardRow:
    name: str
    fund: float | None
    champ: float | None
    sharpe: float | None
    max_dd: float | None
    wf: str | None
    flip: bool | None
    path: str


def _stem_label(path: Path) -> str:
    # monthly-lb252-tilt10-5y-20261228-181705 → monthly-lb252-tilt10
    stem = path.stem
    if "-5y-" in stem:
        return stem.rsplit("-5y-", 1)[0]
    return stem


def load_scoreboard(
    research_dir: Path,
    *,
    limit: int = 20,
    pattern: str = "*-5y-*.json",
) -> list[ScoreboardRow]:
    """Load trial JSONs that carry a ``fund`` metric; newest first then rank by fund."""
    if not research_dir.is_dir():
        return []
    rows: list[ScoreboardRow] = []
    for path in sorted(research_dir.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            data = json.loads(path.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        # Legacy RSI snippets wrote fund/champ/flip; `aihf research verify`
        # writes challenger_return/incumbent_return/promote (+ optional aliases).
        fund = data.get("fund", data.get("challenger_return"))
        if fund is None:
            continue
        champ = data.get("champ", data.get("incumbent_return"))
        sharpe = data.get("sharpe", data.get("challenger_sharpe"))
        max_dd = data.get("max_dd", data.get("challenger_max_dd"))
        wf = data.get("wf")
        if wf is None and data.get("challenger_wf_beat") is not None:
            years = data.get("challenger_wf_years")
            wf = f"{data['challenger_wf_beat']}/{years}" if years is not None else str(data["challenger_wf_beat"])
        flip_raw = data.get("flip", data.get("promote"))
        rows.append(
            ScoreboardRow(
                name=_stem_label(path),
                fund=float(fund) if fund is not None else None,
                champ=float(champ) if champ is not None else None,
                sharpe=float(sharpe) if sharpe is not None else None,
                max_dd=float(max_dd) if max_dd is not None else None,
                wf=str(wf) if wf is not None else None,
                flip=bool(flip_raw) if flip_raw is not None else None,
                path=str(path),
            )
        )
        if len(rows) >= limit:
            break
    rows.sort(key=lambda r: (r.fund is not None, r.fund or 0.0), reverse=True)
    return rows


def format_scoreboard(rows: list[ScoreboardRow], *, champ_hint: float | None = None) -> str:
    lines = ["RSI research scoreboard (educational; never deploys):"]
    if not rows:
        lines.append("  (no trial artifacts found)")
        return "\n".join(lines)
    if champ_hint is not None:
        lines.append(f"  champ_hint: {champ_hint:+.1%}")
    for i, r in enumerate(rows, 1):
        fund = f"{r.fund:+.1%}" if r.fund is not None else "—"
        sharpe = f"{r.sharpe:.2f}" if r.sharpe is not None else "—"
        dd = f"{r.max_dd:.1%}" if r.max_dd is not None else "—"
        wf = r.wf or "—"
        flip = "FLIP" if r.flip else ("no" if r.flip is False else "—")
        gap = ""
        if r.fund is not None and champ_hint is not None:
            gap = f"  gap={r.fund - champ_hint:+.1%}"
        lines.append(
            f"  {i:2d}. {r.name:<40} fund={fund}  sharpe={sharpe}  dd={dd}  wf={wf}  flip={flip}{gap}"
        )
    return "\n".join(lines)


def scoreboard_dict(rows: list[ScoreboardRow]) -> dict:
    return {"n": len(rows), "rows": [asdict(r) for r in rows]}
