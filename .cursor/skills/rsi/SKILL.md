---
name: rsi
description: >-
  Runs one Recursive Self-Improvement (RSI) cycle for this repo: read
  VISION/ROADMAP and docs/rsi memory, pick one small slice, implement, test,
  update memory (and optionally this skill), commit, and open a PR without
  merging. Use when the user asks for RSI, self-improvement, roadmap-driven
  evolution, /rsi, or 跑一轮 RSI / 自进化.
---

# RSI — Recursive Self-Improvement

Project skill for `ai-hedge-fund`. Spec: `docs/superpowers/specs/2026-12-28-rsi-skill-design.md`.

Educational / research only. Not investment advice. Never enable live trading.

## Hard gates

- One invocation = **one small PR**, or a clean **blocked** stop (no broken PR).
- **Do not merge.** No force-push. No git config changes. No secrets / `.env` in commits.
- Tests must pass before opening a PR (`poetry run pytest hedge_fund` or the tightest subset that covers the slice).
- Honor `VISION.md`: point-in-time honesty; LLM never places trades; risk caps are hard; paper before live.
- Edit this `SKILL.md` only when this cycle proves a **process** defect. PR body must include **Skill changes**.
- YAGNI: no unrelated refactors. Fund Level-2 (lab / CPCV-PBO / auto-promotion) only if user focus or ROADMAP selection names it.

## Bootstrap

If `docs/rsi/` is missing, create `state.md`, `lessons.md`, and `changelog.md` using the structures already in the repo (or the design spec), then continue.

## Cycle (do in order)

### 1. Read context

Read:

- `VISION.md` (principles)
- `ROADMAP.md` (capability map)
- `docs/rsi/state.md`
- `docs/rsi/lessons.md` (skim newest entries)
- Optional user focus from the triggering message

### 2. Select exactly one slice

1. **User focus** — If the user named a goal, pick the smallest PR-sized slice inside it.
2. **Resume** — Else use `state.md` → `next` if still valid and not blocked/open-PR-covered.
3. **ROADMAP** — Else prefer `🚧`, then `⬜`, respecting documented dependencies.
4. **Skip** — Open-PR-covered items; unresolved `blocked`; live-trading / secrets work.

Write selection into `state.md`: set `current`, `status: in_progress`.

### 3. Implement

- Branch from an up-to-date base (`git checkout -b rsi/<short-slug>`).
- Change only what the slice needs. Follow existing code patterns.
- Apply relevant notes from `docs/rsi/lessons.md`.

### 4. Test

```bash
poetry run pytest hedge_fund
```

If the slice is narrowly scoped and full suite is excessive, run the focused tests first, then at least the packages you touched. **Failing tests ⇒ fix or stop.**

On hard stop: add a `blocked` entry with reason + evidence; set `status: blocked`; do **not** open a PR; commit memory updates only if useful; stop.

### 5. Update memory

On success path:

- Append a lesson only if something non-obvious was learned (`docs/rsi/lessons.md`, newest on top).
- Append a changelog row (`docs/rsi/changelog.md`, newest on top): date, slice title, PR (fill after open), outcome `open`.
- Clear `current`; set `status: idle`; refresh `next` (1–3 candidates); set `last_pr` after the PR exists.
- If editing this skill: keep the diff minimal and justified in the PR body.

### 6. Commit and open PR

- Commit with a concise why-focused message (user rules / repo style).
- Push with `-u` and open a PR via `gh pr create`. **Do not merge.**

### PR body template

```markdown
## Summary
- **Slice:** <title>
- **ROADMAP / VISION anchor:** <item or principle>

## Changes
- <bullets>

## Tests
- Command(s) run: …
- Result: pass

## Memory / skill
- docs/rsi updated: yes/no — <what>
- SKILL.md updated: yes/no — <why, if yes>

## Risks / out of scope
- …
```

## After the PR

Stop. Tell the user the PR URL and the proposed `next` candidates. Wait for human review/merge.
