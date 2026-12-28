# Quality Long-Hold Mandate — Design

Date: 2026-12-29  
Status: draft for user review  
Educational / research only. Not investment advice. No live trading in v1.

## Goal

Replace the “momentum on a hand-picked mega-cap pool” primary research path with a **quality long-hold** book:

1. **Rules** (Futu OpenD financials + valuation snapshots) screen a candidate universe.
2. **Equal-weight long-only** hold with **quarterly** rebalance.
3. **Cursor SDK** (`CURSOR_API_KEY`) runs only on rebalance days to **veto / suggest replacements** for proposed adds/drops.
4. Compare fairly against: (a) current us20 momentum hybrid, (b) us20 buy-and-hold equal-weight.

Success for v1: runnable paper/backtest path, PIT-honest as far as OpenD allows, Cursor optional with rule-only fallback, documented vs-SPY and vs-baselines on the same window used in `docs/rsi/state.md` when data coverage allows.

## Non-goals (v1)

- Live broker execution.
- Daily/weekly LLM calls.
- Using Cursor IDE chat as the model runtime.
- Perfect Compustat-grade PIT; we document OpenD limitations explicitly.
- Replacing the RSI skill or deleting momentum (momentum remains a baseline comparator).

## Locked decisions

| Topic | Choice |
|-------|--------|
| Architecture | **C** — rules screen pool; LLM only for replace/veto |
| LLM runtime | **Cursor SDK** (`cursor_sdk` + `CURSOR_API_KEY`), not `make_llm` providers |
| Fundamentals | **Futu OpenD** — `get_financials_statements`, `get_market_snapshot` (and related as needed) |
| Cadence | **Quarterly** rebalance |
| Portfolio | Long-only, equal-weight among accepted names, single-name cap **25%**, gross ≤ 100% |
| LLM failure | Fall back to **rules-only** weights for that rebalance; log the failure |

## Architecture

```text
OpenD (quotes + financials)
        │
        ▼
 FutuClient extensions ──► QualityScreener (rules → candidate set)
        │
        ▼
 Quarterly rebalance planner (adds / drops vs current book)
        │
        ├─ rules-only path ──────────────────────────────┐
        │                                                │
        └─ CursorVetoAdapter (Agent.prompt / send) ──────┤
                 keep | veto | replace(ticker)           │
                                                         ▼
                                              blend_signals / risk limits
                                                         │
                                              backtest | paper tick
```

### Components

1. **`FutuClient` financial surface** (`hedge_fund/data/futu_client.py` + tests)  
   - `get_financials_statements(code: str)` already returns a dict with `structure_list` / `report_list`. Wrap into typed helpers.  
   - Snapshot fields already available: `pe_ttm_ratio`, `pb_ratio`, `earning_per_share`, `net_profit`, `net_asset`, `total_market_val`, etc.  
   - Map engine tickers ↔ `US.TICKER` via existing `to_futu_code`.  
   - Cache statements on disk under `~/.hedge-fund/cache/` with clear keys; respect OpenD rate limits (same lesson as history kline: no nibbling).

2. **`QualityScreener`** (new, small module under `hedge_fund/data/` or `hedge_fund/signals/`)  
   - Input: investable universe (start from a liquid US large-cap list larger than us20, e.g. 50–100 hand-seeded tickers in `docs/rsi/universes/` — **not** the momentum us20 as the only screen input).  
   - Rules (v1 defaults; thresholds in one config object):  
     - Prefer positive trailing earnings / EPS when present.  
     - Exclude extreme leverage proxies if computable from statements; otherwise skip that rule and document.  
     - Soft valuation gate (only when PIT-safe): drop names with missing or extreme `pe_ttm` (default cap **80**).  
     - Cursor may **veto** adds/drops or **replace** only with another **rule-passing** name — it cannot admit names the screener rejected.  
     - Rank by a simple quality score (e.g. earnings yield + stability of recent annual net profits when present); take **Top N = 20**.  
   - Output: ordered candidate list + per-name metrics for the LLM prompt.

3. **`CursorVetoAdapter`**  
   - Env: `CURSOR_API_KEY` required when `HEDGE_FUND_QUALITY_LLM=cursor` (default on for paper; off in unit tests).  
   - On each quarterly rebalance: prompt with current holdings, proposed adds/drops, and OpenD metrics.  
   - Structured response: JSON `{ "veto_adds": [...], "veto_drops": [...], "replace": { "out": "X", "in": "Y" } }` with schema validation.  
   - Timeout/budget: one Agent call per rebalance (not per name). Model id configurable (default `composer-2.5`).  
   - Does **not** place orders; only edits the candidate set before sizing.

4. **Mandate**  
   - New template: `docs/rsi/mandates/sim-1m-quality.yaml` — long-only, quarterly, same risk DD philosophy as quality hold (suggest `max_drawdown_pct: 0.35` initially; no DD-halve).  
   - Model: either a thin `QualityHoldModel` that emits equal conviction for screener-accepted names as of `date`, or reuse a dedicated quant that reads a side-channel “accepted set” produced by the planner. Prefer a **QuantModel** `quality_hold` that calls screener+veto inside `predict` only on rebalance dates is awkward; better: **pipeline stage or fund hook** that sets the active universe/weights quarterly.  
   - Practical v1: implement `quality_hold` QuantModel whose `predict` returns a constant positive score for names in the **precomputed accepted set for that quarter** (lookup table built in backtest setup / paper tick prologue). Keeps `blend_signals` unchanged.

5. **Backtest / paper**  
   - Same `backtest_fund` / `aihf paper` paths; universe flag passes the **investable screen list**; accepted set ≤ Top N.  
   - Comparison script or RSI verify notes in `docs/rsi/`.

## Data / PIT honesty

- Snapshot PE/PB are **as-of request time** in live/paper; for historical backtest, prefer **statement `report_list` periods** and only use metrics from reports with `date_time_str` ≤ session date. If a field is only available via live snapshot, **do not** use it in historical backtests — use statement-derived fields or abstain that rule historically.  
- Document in lessons when OpenD lacks filing timestamps: fall back to fiscal period end + conservative lag (e.g. **60 calendar days** after period end) when publish time missing.  
- No lookahead: screener for session `T` may not see reports that fail the lag rule.

## Cursor SDK integration notes

- Official surface is an **Agent**, not chat-completions. v1 wraps `Agent.prompt(...)` (Python `cursor_sdk`) with a single prompt string including JSON schema instructions.  
- Dependency: add `cursor-sdk` (or documented package name from Cursor docs) behind an optional extra / soft import so CI without the key still runs rule-only tests.  
- Cost control: quarterly calls only; cache prompt hash → response for deterministic replay in research.

## Testing

- Unit: statement parsing, lag rule, screener ranking, veto JSON parse, fallback on LLM error.  
- No network in default pytest; fixture dicts shaped like OpenD `report_list`.  
- Optional `@pytest.mark.integration` for live OpenD + Cursor when env keys present.

## Rollout / RSI memory

- After implementation: one RSI cycle updates `docs/rsi/state.md` with quality vs momentum vs buy-hold metrics.  
- Paper promote remains human-gated (VISION).

## Open parameters (defaults fixed for v1)

| Parameter | Default |
|-----------|---------|
| Top N | 20 |
| Rebalance | quarterly |
| PE soft cap (when PIT-safe) | 80 |
| Report lag if no publish time | 60 days |
| Single-name cap | 25% |
| Cursor model | composer-2.5 |
| LLM calls | 1 per rebalance |

Changing these later is config-only where possible.
