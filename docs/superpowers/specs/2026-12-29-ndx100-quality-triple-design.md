# NDX100 Universe + Quality Triple Sleeve

**Date:** 2026-12-29  
**Status:** Approved for implementation planning  
**Scope:** Static Nasdaq-100 research universe + challenger mandates that add a `quality_hold` sleeve onto the current dual champion (residmom + stat_arb). Process/evaluation only until a rolling verify gate flips.

> Educational / research project. Not investment advice; not for live trading.

## Problem

1. The RSI champion invests only from a hand-curated **us20** list. The user wants a stock-selection flow whose **candidate pool is the Nasdaq-100**.
2. Separately, the user wants a **quality (fundamental) sleeve** added to the dual book (resid 57% + statarb 43%).
3. Prior RSI trials showed quality on us20 tends to **dilute** full-sample return; quality alone worked better on a larger pool (us50) and quarterly cadence. NDX100 is a better candidate pool for the quality screen than us20.
4. The research verify window now rolls through `completed_through()` (including partial 2026). Any new book must be judged on that window, where the current dual already **misses SPY in 2026**.

## Goals

- Add a dated static universe file for Nasdaq-100 constituents usable by `aihf research verify --universe …`.
- Build **challenger** mandates (do not overwrite `docs/rsi/mandates/sim-1m.yaml`) that run the champion dual parameters plus a small `quality_hold` sleeve, evaluated primarily on NDX100.
- Document the two-layer selection story: **pool = NDX100**, **picks = model top_k / quality screen**.
- Run rolling verify (and a us20 control) and only flip if `should_flip_champion` passes against the incumbent on the same window/universe rules agreed below.

## Non-goals

- No live/dynamic NDX reconstitutions or official index license integration.
- No automatic demotion of the us20 dual champion solely because NDX100 results differ.
- No LLM quality veto in gate runs (`HEDGE_FUND_QUALITY_LLM=off`).
- No paper kill-switch / live broker work.
- No rewriting residual benchmark to QQQ (prior trials: SPY residual wins on mega-cap books).

## Decisions (locked)

| Topic | Choice |
|-------|--------|
| Universe approach | **A — static** `docs/rsi/universes/ndx100.yaml` with as-of + source comment |
| Alphabet | Keep **GOOGL** only (drop **GOOG**) |
| Likely-untradeable / private / noisy symbols from Dec 2026 lists | Start by **excluding** `ANT`, `SPCX`, `HONA`, `MDLN` from the YAML; further drop any ticker OpenD cannot price for the verify window (record drops in the verify note / artifact metadata if easy) |
| Book | Triple: residmom + stat_arb + quality_hold |
| Primary quality weight | **5%** (resid/sa scaled from 57/43) |
| Control weight | **10%** second mandate |
| Resid / SA params | Copy current champion (`halflife_days=126`, `lookback_days=137`, `scale=0.29`, `tilt=1.0`, `min_rel_volume=0.4`; sa `lookback_days=17`; top_k 2 and 1) |
| Quality model | `quality_hold` with `top_n=10` (pool is ~100; larger than us20 experiments) |
| Rebalance | **Monthly** for the triple book (match champion cadence; quality_hold still caches screen per calendar quarter internally) |
| Primary eval universe | `ndx100.yaml` |
| Control eval | Same 5% mandate on **us20** once (pool-change attribution) |
| Gate window | Rolling: `2021-01-01` → `completed_through()` (or explicit `--end` through latest completed session) |
| Flip rule | Only if challenger beats incumbent on WF / OOS / full-sample return via existing `should_flip_champion`; else ship trial, update RSI memory, **do not** replace `sim-1m.yaml` |
| Incumbent for NDX100 verify | Still `docs/rsi/mandates/sim-1m.yaml` (same policy), run on the **same** `--universe` as the challenger for an apples-to-apples flip test on NDX100 |

### Weight math

From champion 0.57 / 0.43:

- **5% quality:** resid \(0.57\times0.95=0.5415\), sa \(0.43\times0.95=0.4085\), quality \(0.05\)
- **10% quality:** resid \(0.57\times0.90=0.513\), sa \(0.43\times0.90=0.387\), quality \(0.10\)

## Design

### Components

| Path | Role |
|------|------|
| `docs/rsi/universes/ndx100.yaml` | Static Nasdaq-100-ish research universe (~96 tickers after Alphabet / private filters); header documents as-of (~2026-12-28) and that it is **not** a live index feed |
| `docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml` | Challenger: dual params + quality 5% |
| `docs/rsi/mandates/sim-1m-triple-ndx-q10.yaml` | Control: quality 10% |
| RSI memory (`state.md` / `changelog.md` / `lessons.md`) | Record verify metrics; no auto flip |
| Existing `quality_hold` / `quality_screener` | Unchanged API; universe injected by backtest/verify as today |

### Selection flow

```
NDX100 static list (candidate pool)
        │
        ├─ residual_momentum → long_only top_k=2   (54.15% or 51.3%)
        ├─ stat_arb          → long_only top_k=1   (40.85% or 38.7%)
        └─ quality_hold      → screen_quality top_n=10, equal-weight accepted set (5% or 10%)
                │
                └─ monthly fund blend + risk caps (max_position_pct=0.43, max_adv_pct=0.1, …)
```

### Data / PIT notes

- Prices and annual financials via Futu OpenD (same as other RSI verifies).
- `quality_screener` uses PIT `get_financial_metrics` (annual). Snapshot valuation fields that are request-time (if any) remain subject to existing lessons — do not invent new PIT claims.
- Static NDX100 **does not** reproduce historical index membership; this is an intentional YAGNI trade-off (Approach A). Call that out in lessons if the book is shipped.

### Verification plan

1. Unit/smoke: universe YAML loads; mandates validate via existing `load_spec`.
2. `HEDGE_FUND_QUALITY_LLM=off`
3. `aihf research verify docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml --universe docs/rsi/universes/ndx100.yaml --slug triple-ndx-q05`
4. Same for `…-q10.yaml` / `triple-ndx-q10`
5. Control: q05 mandate × `us20.yaml` / `triple-ndx-q05-us20`
6. Compare printed WF years (expect 2026 `partial` present), OOS, returns vs incumbent on the same universe.
7. Update RSI memory with numbers; flip champion **only** if gate says promote **and** human accepts (existing promote-check culture).

### Error handling

- Missing prices for a subset of NDX names: drop or abstain per existing backtest behavior; if the run fails loudly, trim YAML to OpenD-priceable names and re-run (document the trim).
- OpenD down: mark blocked; do not fake metrics.

## Success criteria

1. `ndx100.yaml` exists and is usable as `--universe`.
2. q05 and q10 challenger mandates exist and load.
3. At least one rolling verify artifact for q05 on NDX100 is recorded in RSI memory with year rows including 2026.
4. Champion file unchanged unless flip criteria are explicitly met and accepted.
5. Spec/plan state clearly that the pool is a **static snapshot**, not live NDX reconstitutions.

## Follow-ups (out of scope)

- PIT historical NDX membership.
- Sleeve-specific universes (quality on NDX, resid on us20).
- Larger quality weight frontier beyond 5/10.
- Refresh script for `ndx100.yaml` from an official feed.
