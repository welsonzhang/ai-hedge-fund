# Rolling Verify Window — Catch Post-Sample Underperformance

**Date:** 2026-12-29  
**Status:** Approved for implementation planning  
**Scope:** Process-only — research verify / walk-forward defaults. No champion mandate or alpha changes.

> Educational / research project. Not investment advice; not for live trading.

## Problem

`aihf research verify` and calendar walk-forward hard-code **2021-01-01 → 2025-12-31**. The dual residual + stat_arb champion flips on that window (WF 5/5, full-sample beat SPY), but the same mandate on **2026 YTD** (us20) posts about **−9.9% vs SPY +9.3%**. Because 2026 is outside the gate, that failure never blocks promotion.

## Goal

Make the default verify window **roll forward with available history** so a calendar year that already has sessions (including a partial current year) participates in full-sample return, WF beat counts, and `should_flip_champion` — without changing portfolio rules.

## Non-goals

- No change to `docs/rsi/mandates/sim-1m.yaml` weights, models, or risk caps.
- No automatic demotion / rewrite of `last_accepted` solely because the new window fails.
- No holdout-only secondary gate (Approach C) and no fixed 5-complete-year roll that drops 2021 (Approach B).
- No paper runtime kill-switch or live trading hooks.
- No requirement to re-score the entire historical artifact archive under the new default.

## Decision (Approach A)

1. **Full-sample default:** `start=2021-01-01`, `end=` latest completed US equity session (same notion as `aihf backtest` when `--end` is omitted), not a frozen `2025-12-31`.
2. **Walk-forward:** Derive year range from the verify `start`/`end` ISO dates. Each calendar year runs from `max(year-01-01, start)` through `min(year-12-31, end)`. A truncated final year is still one WF row (mark `partial=True` in the year row / report when `end < YYYY-12-31`).
3. **Flip gate:** Keep `should_flip_champion` semantics (WF `n_beat` ≥ incumbent, OOS beat-rate ≥, full-sample return ≥). Partial years count like full years for `n_beat` — they are not skipped. Callers that need the old window pass `--end 2025-12-31` explicitly.
4. **Docs / skill:** RSI skill and verify CLI help text stop saying a fixed “5y … 2025-12-31”; describe rolling `2021 → latest session`. Artifact filenames may keep a `-5y-` slug for scoreboard glob compatibility, or accept a generic slug — prefer **minimal churn**: keep existing `*-5y-*.json` pattern unless a one-line scoreboard glob update is trivial.
5. **Gate CLI:** `aihf research gate` uses the same default `end` resolution as verify for consistency.

## Design

### Components

| Unit | Change |
|------|--------|
| `hedge_fund.validation.walk_forward` | Add helpers to map ISO `start`/`end` → per-year windows; extend `YearResult` with `partial: bool = False`; `walk_forward_calendar` accepts `start`/`end` (or year bounds derived from them). Preserve existing `start_year`/`end_year` kwargs for unit tests by implementing years-from-ISO as the primary path. |
| `hedge_fund.research.verify.run_verify` | Default `end=None` → resolve latest session; pass window into full-sample backtests and WF. |
| `hedge_fund.run` verify + gate | Default `--end` to `None` / sentinel meaning “latest completed session”; resolve before calling verify/gate. Default `--start` remains `2021-01-01`. |
| Latest-session helper | Reuse `hedge_fund.data.sessions.completed_through()` (same as omitted `aihf backtest --end`). Pure calendar (yesterday America/New_York); no OpenD. Live prices still required to run the backtest itself. |
| RSI `SKILL.md` | One short update to the 5y verify snippet defaults. |
| Tests | Unit tests for partial final year, inclusive multi-year mapping, and CLI/default wiring without OpenD where possible. |

### Data flow

```
CLI verify [--start 2021-01-01] [--end omitted]
  → resolve end = latest completed session
  → backtest_fund(chal/champ, start, end)
  → walk_forward_calendar(run, start=start, end=end)  # includes partial 2026 if end in 2026
  → CPCV gate on aligned NAV
  → should_flip_champion(...)
  → artifact + YearRow(partial=…)
```

### Error handling

- Invalid `end < start` → existing / clear ValueError.
- Default end always comes from `completed_through()` when `--end` is omitted — never silently substitute `2025-12-31`.
- OpenD failures during the backtest fail loudly (unchanged).
- Explicit `--end 2025-12-31` remains the reproducibility path for old scoreboard comparisons.

### Testing

- `calendar` / WF: 2021-01-01 → 2026-12-28 yields years 2021–2026 with 2026 `partial=True` and end date `2026-12-28`.
- `should_flip_champion` unchanged behavior when inputs are equal / regressing.
- CLI help or argparse default documents rolling end (smoke via existing `test_run` patterns if cheap).

## Out-of-scope follow-ups (later RSI slices)

- Re-verify current champion under the new window and record `PROMOTE` / 2026 row in `docs/rsi/state.md` (memory only; no auto flip-back).
- Optional trailing excess vs SPY monitor for paper promote-check.
- Scoreboard labeling of window `start`/`end` inside artifacts (verify payload already can store paths; adding `start`/`end` fields is nice-to-have in the same PR if ≤ few lines).

## Success criteria

1. Default `aihf research verify …` without `--end` includes the current calendar year through the latest session in WF and full-sample metrics.
2. `--end 2025-12-31` reproduces the prior fixed window.
3. Unit tests pass without claiming a champion change.
4. Spec / skill text no longer instruct agents to treat 2025-12-31 as the permanent gate end.
