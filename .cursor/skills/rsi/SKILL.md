---
name: rsi
description: >-
  Runs one automated Recursive Self-Improvement (RSI) cycle for ai-hedge-fund:
  read docs/rsi memory + VISION/ROADMAP, pick one small slice (default goal:
  beat SPY on a 5y Futu backtest), implement, pytest, optional 5y backtest
  gate, update memory, commit, open a PR without merging. Use when the user
  asks for RSI, self-improvement, 自迭代, 自进化, /rsi, 跑一轮 RSI, or beat SPY.
---

# RSI — Recursive Self-Improvement (automated)

Project skill. Spec: `docs/superpowers/specs/2026-12-28-rsi-skill-design.md`.

Educational / research only. Not investment advice. Never enable live trading.

## Default goal (from `docs/rsi/state.md`)

Unless the user overrides: **beat `SPY` on a ~5y backtest** with `$1,000,000` sim capital and **Futu OpenD** (`HEDGE_FUND_DATA_PROVIDER=futu`). Compare every alpha/policy slice to:

1. SPY total return over the same window
2. The recorded **baseline** (and last accepted slice) in `docs/rsi/state.md`

Keep a slice only if it beats **both** (or document why a process-only slice skips the gate).

## Hard gates

- One invocation = **one small PR**, or a clean **blocked** stop.
- **Do not merge.** No force-push. No git config changes. No secrets / `.env` in commits.
- Unit tests must pass before claiming success.
- Alpha/policy slices that change signals or portfolio rules must run the **verify gate** below when OpenD is up; if OpenD is down, mark `blocked` with evidence (do not fake metrics).
- Honor `VISION.md`: PIT honesty; LLM never places trades; risk caps hard; paper before live.
- Edit this `SKILL.md` only when a **process** defect is proven; PR needs **Skill changes**.
- YAGNI. No live broker work.

## Bootstrap

If `docs/rsi/` is missing, create `state.md`, `lessons.md`, `changelog.md` from the design spec / existing templates.

## Environment

```bash
source .venv/bin/activate   # or: uv run …
export HEDGE_FUND_DATA_PROVIDER=futu
# OpenD must listen on 127.0.0.1:11111 for Futu verifies
```

Tests (poetry may be absent — prefer venv):

```bash
python -m pytest hedge_fund/data/test_futu_client.py hedge_fund/signals/test_momentum.py hedge_fund/test_run.py -q
# broaden if the slice touches more packages
```

### Verify gate (alpha/policy slices)

Prefer the packaged gate (full-sample + calendar WF + CPCV OOS + `should_flip_champion` + artifact).
Default window: `2021-01-01` → latest completed session (`completed_through`). Partial current calendar years count in WF.
To reproduce the legacy fixed window: `--end 2025-12-31`.

```bash
aihf research verify docs/rsi/mandates/<challenger>.yaml \
  --slug <short-slug>
# optional: --champion docs/rsi/mandates/sim-1m.yaml
# optional: --universe docs/rsi/universes/us20.yaml
# optional: --end 2025-12-31   # legacy fixed window
```

Fallback smoke (no flip gate; example fixed window):

```bash
aihf backtest docs/rsi/mandates/sim-1m.yaml \
  --universe AAPL,MSFT,NVDA,GOOGL,AMZN \
  --start 2021-01-01 --end 2025-12-31
```

Record fund return, SPY return, excess, Sharpe, max DD, WF, OOS, promote, artifact path into `state.md`.

After bad OpenD sessions: `rm -rf ~/.hedge-fund/cache/data` if cache may be poisoned (see lessons).

## Cycle (do in order)

### 1. Read context

`VISION.md`, `ROADMAP.md`, `docs/rsi/state.md`, `docs/rsi/lessons.md` (newest first), user focus.

### 2. Select one slice

1. User focus override  
2. Else `state.md` → `next[0]` if valid  
3. Else ROADMAP `🚧` then `⬜`  
4. Skip open-PR / unresolved blocked / live-trading / secrets  

Set `current`, `status: in_progress`.

### 3. Implement

Branch `rsi/<short-slug>` if not already on a feature branch. Minimal diff. Apply lessons.

### 4. Test + verify

- Focused pytest → pass  
- If alpha/policy: `aihf research verify` → compare to SPY + champion; honor printed `PROMOTE`  
- Champion flip only via `should_flip_champion` (WF years ≥, CPCV OOS beat-rate ≥, **and** full-sample total return ≥ incumbent when returns are passed)  
- Fail or underperform ⇒ fix once, or `blocked` with numbers; **no bad PR**

### 5. Update memory

- Lesson if non-obvious  
- Changelog row  
- Refresh `baseline` / `last_accepted` when a slice beats SPY+prior  
- `status: idle`, clear `current`, refresh `next`  
- Optional skill edit (process only)

### 6. Commit / PR

Commit. `git push -u` + `gh pr create` when auth works; else commit locally and report the blocker + branch name. **Do not merge.**

### PR body

```markdown
## Summary
- **Slice:** …
- **Goal gate:** beat SPY 5y — fund …% vs SPY …% (excess …); vs baseline …

## Changes
- …

## Tests
- pytest: …
- 5y backtest: … (artifact path)

## Memory / skill
- docs/rsi: …
- SKILL.md: yes/no

## Risks / out of scope
- …
```

## After one cycle

Report: slice, metrics, PR/branch, next candidates. If the user asked to **自迭代** / keep going and the gate passed or a clear next slice remains, continue with **one more** cycle in the same session unless blocked.
