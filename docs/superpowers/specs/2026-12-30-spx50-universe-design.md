# SPX50 Liquid Universe — Dual Verify on S&P 500 Top 50

**Date:** 2026-12-30  
**Status:** Approved for implementation planning  
**Scope:** Static S&P 500 liquid top-50 research universe + rolling verify of the current dual champion (and optional quality-triple control). No automatic champion flip across universes.

> Educational / research project. Not investment advice; not for live trading.

## Problem

The RSI champion dual (residmom + stat_arb) is tuned and gated on **us20**. An NDX100 experiment showed the same policy **fails vs SPY** on a tech-heavy Nasdaq pool (~+32% vs SPY +116%). The user wants the candidate pool to come from the **S&P 500**, starting with a **liquid top-50** slice (not the full ~500).

## Goals

- Add `docs/rsi/universes/spx50.yaml`: static snapshot of ~50 large, liquid S&P 500 names by index weight (as-of ~2026-12), with **GOOGL only** (no GOOG) and **us20 ⊆ spx50**.
- Run rolling `aihf research verify` of `docs/rsi/mandates/sim-1m.yaml` on `spx50` (challenger = incumbent same mandate for baseline metrics + year rows).
- Optionally run `sim-1m-triple-ndx-q05` on `spx50` once to see if 5% quality still dilutes on a wider SPX pool.
- Record results in RSI memory; **do not** replace the us20 champion solely because spx50 numbers differ (cross-universe returns are not comparable for flip).

## Non-goals

- Full S&P 500 (~500) universe.
- Live/dynamic SPX reconstitutions.
- Changing `sim-1m.yaml` weights/params in this slice.
- Treating spx50 PROMOTE vs a same-file self-compare as a production flip.
- Rebuilding NDX100 work.

## Decisions (locked)

| Topic | Choice |
|-------|--------|
| Size | **Top 50** by S&P 500 weight (Approach A) |
| Source | Public SPX weight table as-of ~2026-12 (e.g. Slickcharts); document in YAML header |
| Alphabet | **GOOGL** only |
| Berkshire | **BRK.B** |
| us20 | Must be a **subset** of spx50 |
| Primary book | Current dual `sim-1m.yaml` |
| Optional second book | `sim-1m-triple-ndx-q05` on spx50 (dilution check) |
| Window | Rolling `2021-01-01` → `completed_through()` |
| OpenD gaps | Trim names that lack closes in-window; re-run universe test; document drops |
| Flip | No us20 champion flip from spx50-only evidence |

### Initial ticker list (50)

Derived from SPX weight rank, skipping GOOG, normalizing BRK.B; verified us20 ⊆ list:

AAPL, MSFT, NVDA, AMZN, AVGO, META, GOOGL, TSLA, BRK.B, LLY, WMT, V, JPM, MU, AMD, XOM, JNJ, MA, CSCO, ABBV, PLTR, COST, CVX, PANW, KO, PG, GE, ORCL, MRK, HD, BAC, UNH, INTC, ANET, PM, RTX, CRWD, TMO, IBM, CAT, TXN, MS, NFLX, AMGN, WFC, AMAT, LIN, GS, DIS, LRCX

## Design

### Components

| Path | Role |
|------|------|
| `docs/rsi/universes/spx50.yaml` | Static universe + as-of header |
| `hedge_fund/data/test_spx50_universe.py` | Invariants: count, uniqueness, us20 ⊆, no GOOG |
| RSI memory | `last_dual_spx50` (+ optional `last_triple_q05_spx50`) |

### Verification plan

1. Unit test loads `spx50.yaml`.
2. `HEDGE_FUND_DATA_PROVIDER=futu`; OpenD on 11111.
3. `aihf research verify docs/rsi/mandates/sim-1m.yaml --champion docs/rsi/mandates/sim-1m.yaml --universe docs/rsi/universes/spx50.yaml --slug dual-spx50`
4. Optional: same for `sim-1m-triple-ndx-q05.yaml` / `triple-q05-spx50`
5. Compare to known us20 rolling dual (~+1021% / WF 5/6 with 2026 miss) **qualitatively** only — different universe.
6. Update `state.md` / `changelog.md` / `lessons.md` if non-obvious.

### Success criteria

1. `spx50.yaml` exists; tests pass; us20 ⊆ spx50; no GOOG.
2. At least one rolling verify artifact for dual on spx50 with year rows (incl. 2026 partial if end mid-year).
3. Champion file unchanged.
4. Docs state this is a **static weight snapshot**, not live SPX membership.

## Follow-ups (out of scope)

- spx100 / full SPX.
- PIT historical membership.
- New alpha tuned specifically on spx50.
