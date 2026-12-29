# RSI Skill Design — Recursive Self-Improvement for AI Hedge Fund

**Date:** 2026-12-28  
**Status:** Approved for implementation planning  
**Scope:** Phase 1 — project-side RSI (Cursor skill + persistent memory). Fund Level-2 autonomy remains a ROADMAP target advanced *by* this loop, not shipped in Phase 1.

> Educational / research project. Not investment advice; not for live trading.

## Problem

The repo already encodes a long-horizon vision (`VISION.md`) and a capability map (`ROADMAP.md`), including aspirational **fund self-improvement** (research lab → validation gate → human-approved promotion). There is no durable agent workflow that:

1. repeatedly picks the next valuable slice of work,
2. implements it safely,
3. records what was learned, and
4. can improve the workflow itself.

Without that loop, progress depends on ad-hoc chat sessions that forget context and skip the project's own gates.

## Goals

- **Primary (Phase 1):** A Cursor Agent Skill that runs one RSI cycle per invocation: select → implement → test → update memory (and optionally the skill) → commit → open a PR (do not merge).
- **Secondary (later cycles):** Use the same loop to advance ROADMAP items toward fund Level-2 autonomy (strategy generator, validation gate, auto-promotion with human approval).
- **Default priority:** Follow `ROADMAP.md`; a user focus override can redirect a single cycle.
- **Memory:** Persist in-repo under `docs/rsi/`; the skill may edit its own `SKILL.md` when process defects are proven, with those edits in the same PR.

## Non-goals (Phase 1)

- No `aihf rsi` CLI runner, cron daemon, or unattended multi-PR marathons.
- No automatic merge; no force-push; no git config changes.
- No live trading enablement; no handling of secrets / `.env` contents.
- No implementation of CPCV/PBO, research lab, or auto-promotion *as part of the skill scaffold* — only as future RSI cycle targets when ROADMAP/user focus says so.
- No second skill (`rsi-fund`) until Level-2 prerequisites exist.

## Constraints (from product principles)

Honor `VISION.md` hard lines whenever a cycle touches trading/research code:

- Point-in-time honesty; no lookahead.
- Backtest path is the live path.
- LLMs form views / narrate; deterministic code sizes and places orders; risk caps are hard.
- Self-improvement of *strategies* stays gated (validation + human approval by default) — when that product work is eventually built.
- Paper before real; live opt-in and off by default.
- Keep PRs small and focused (matches project contribution guidelines).

## Architecture

Two artifacts with split responsibility:

```
.cursor/skills/rsi/SKILL.md     # orchestration rules (may self-edit under gates)
docs/rsi/state.md               # current / next / blocked / last_pr
docs/rsi/lessons.md             # reusable pitfalls and conventions
docs/rsi/changelog.md           # one line per completed cycle
```

Optional: `.cursor/skills/rsi/pr-template.md` if the PR body template makes `SKILL.md` too long.

### Cycle data flow

```
Trigger: user invokes RSI ("/rsi", "跑一轮 RSI", optional focus override)
  → Read VISION.md, ROADMAP.md, docs/rsi/*
  → Select exactly one PR-sized slice
  → Implement
  → Run tests (poetry run pytest hedge_fund — or the subset the slice requires)
  → On failure: fix, or record blocked with evidence and stop (no bad PR)
  → Update docs/rsi/*; optionally edit SKILL.md if process defect proven
  → Commit → open PR (do not merge)
  → Stop
```

## Slice selection

1. **User focus override** — If the user names a goal, decompose only within that goal into one minimal PR-sized slice.
2. **Resume** — Else use `docs/rsi/state.md` `next` if present and still valid.
3. **ROADMAP scan** — Else prefer `🚧` items, then `⬜`, respecting documented dependencies (e.g. auto-promotion depends on research lab + validation gate).
4. **Skip** — Items already covered by an open PR; `blocked` entries whose reason is unresolved; anything that enables live trading or requires secrets.
5. **Bookkeeping** — At cycle start, set `current` and `status: in_progress`. On success: append `changelog.md`, set `last_pr`, refresh `next`, clear `current`, set `status: idle`. On hard stop: keep the item under `blocked`, set `status: blocked`, do not open a PR.
6. **Bootstrap** — If `docs/rsi/` is missing, create the three files with empty structure before selection (first run only).

**Cadence rule:** One invocation = one small PR (or a clean blocked stop).

## Safety gates

- Tests must pass before opening a PR; otherwise stop with `blocked` + evidence.
- Do not merge; do not force-push; do not change git config; do not commit secrets.
- Do not enable live trading or bypass risk / PIT principles.
- Skill self-edits only when this cycle's lesson shows a process defect; PR body must include a **Skill changes** section; no scope expansion "to look smarter."
- YAGNI: no unrelated refactors; no fund Level-2 work unless focus/ROADMAP selects it.

## File contracts

### `docs/rsi/state.md`

Minimum fields:

- `current` — title + ROADMAP anchor
- `status` — `idle` | `in_progress` | `done` | `blocked`
- `blocked` — list of `{ item, reason, evidence }`
- `next` — 1–3 candidate slices
- `last_pr` — URL or number when available

### `docs/rsi/lessons.md`

Append-only style notes: what failed, what pattern to reuse, interface boundaries worth protecting. Keep entries short and actionable.

### `docs/rsi/changelog.md`

One line per cycle: date, slice title, PR link, outcome (`merged` left for humans later / `open` / `blocked`).

### `SKILL.md` frontmatter

- `name: rsi`
- `description` must state when to use it (RSI cycle, roadmap-driven improvement, self-improvement loop) so the agent can auto-attach appropriately.

### PR body (required sections)

- Slice and ROADMAP/VISION anchor
- What changed
- How tests were run
- Memory / skill updates (explicit yes/no + summary)
- Risks and deliberately out-of-scope items

## Success criteria (Phase 1 done)

- Invoking an RSI cycle causes the agent to follow the skill end-to-end.
- `docs/rsi/` exists and is read/written; a second cycle resumes from `state.md`.
- Default outcome is one reviewable PR, or an explicit blocked stop without a broken PR.
- Documentation states clearly that fund Level-2 autonomy is a later RSI target, not Phase 1 scope.

## Implementation phases (for the subsequent plan)

1. Scaffold `.cursor/skills/rsi/SKILL.md` + empty-but-structured `docs/rsi/*`.
2. Dry-run the selection + PR template logic against current ROADMAP (no product code change required beyond docs/skill).
3. First real RSI cycle (separate invocation): pick one small ROADMAP slice and open a PR using the skill — validates the loop.

Phase 1 deliverable for *this* design's implementation plan is (1) and the structured memory files; (3) is the loop proving itself, not part of scaffolding unless requested.

## Alternatives considered

| Approach | Verdict |
|----------|---------|
| Flow skill + `docs/rsi/` memory | **Chosen** — smallest reviewable loop; fits Cursor skills |
| In-repo RSI runner CLI / cron | Deferred — heavier auth/branch/failure surface; not needed for Phase 1 |
| Dual skills (`rsi-dev` + `rsi-fund`) | Deferred — fund skill would be hollow until lab/gate exist |

## Open points (resolved in brainstorming)

- Evolve codebase first, then fund autonomy via the same loop — **yes**.
- Autonomy ceiling: code → test → commit → PR, no merge — **yes**.
- Priority: ROADMAP default + user override — **yes**.
- Memory in repo + skill may self-edit in PR — **yes**.
- One small PR per invocation — **yes**.
