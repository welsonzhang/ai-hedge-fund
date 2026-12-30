# Futu SIMULATE Broker — Paper Mode Against OpenD Sim Account

**Date:** 2026-12-30  
**Status:** Approved for implementation planning  
**Scope:** Full `FutuSimBroker` implementing the `Broker` protocol against Futu US `TrdEnv.SIMULATE`, selectable from paper deploy/tick. No live (`REAL`) trading.

> Educational / research project. Not investment advice. Default and only supported trade env is SIMULATE.

## Problem

Paper mode today uses `PaperBroker`: local `broker.json` filled at the session's reference close via `SimBroker`. That is **not** Futu's simulated brokerage. OpenD already supports `TrdEnv.SIMULATE` order/position APIs; the project has quote-side `FutuClient` and ticker helpers (`to_futu_code` / `from_futu_code`) but no trade-side broker. VISION requires one `advance` path — only clock, broker, and state storage change across modes.

## Goals

- Implement `FutuSimBroker` satisfying `positions` / `cash` / `place_order` with the existing contract: **complete fill or raise** (no partial fills, no silent drops).
- Wire paper deploy/tick so `fund.yaml` can select `broker: futu_sim` instead of `paper`.
- Hard-lock `TrdEnv.SIMULATE` in code; refuse `REAL`.
- Reuse OpenD host/port env (`FUTU_OPEND_HOST` / `FUTU_OPEND_PORT`) and existing US code mapping.
- Keep `PaperBroker` as the default for offline/tests.

## Non-goals

- Live / `TrdEnv.REAL` broker.
- HK, CN, futures, or multi-market trading in v1 (US securities only).
- Changing `advance`, ledger format, or DataClient.
- Automatic redo via reverse orders on the sim account.
- Dual-writing local `broker.json` while also trading Futu (Approach C rejected).

## Decisions (locked)

| Topic | Choice |
|-------|--------|
| Approach | **A** — synchronous `FutuSimBroker`; book of record is Futu SIMULATE |
| Protocol | Same three methods; full fill or raise |
| Env | `TrdEnv.SIMULATE` only; construct-time reject otherwise |
| Market | US stocks; `AAPL` ↔ `US.AAPL` via existing helpers |
| Order type | Limit (`NORMAL`); buy slightly above ref, sell slightly below, then poll to fill |
| Fill price | Actual Futu average fill — **do not** stack `TradingCosts` on top |
| Deploy | `broker: "paper" \| "futu_sim"`; `futu_sim` skips `broker.json` |
| Acc | `acc_id` required in `fund.yaml` for `futu_sim`. Deploy may auto-pick only when OpenD lists exactly one US SIMULATE account, then persist that id. |
| Deploy gate | Refuse deploy if sim positions non-empty, or if sim USD cash ≠ `spec.capital` (exact float match after OpenD query). User resets/aligns the sim account or changes capital. |
| First reconcile | Same rule as every tick: broker book must match ledger; mismatch raises. |
| Fill wait | Poll up to **30s** (0.5s interval); then cancel + raise. |
| Redo | Allowed only if Futu book already matches pre-session replay; else refuse (manual align / new fund). |
| Costs field | `FundSpec.costs` ignored on `futu_sim` execution path. |

## Design

### Architecture

```
paper tick / advance
        │
        ▼
  Broker protocol          ← unchanged
        │
   ┌────┴────┐
   │         │
PaperBroker  FutuSimBroker
 (broker.json)    │
                  ├─ trade session (OpenSecTradeContext)
                  ├─ hard-lock TrdEnv.SIMULATE
                  └─ to_futu_code / from_futu_code
```

### Components

| Piece | Role |
|-------|------|
| `hedge_fund/brokers/futu_sim.py` (`FutuSimBroker`) | Protocol impl: query positions/cash; place + poll orders; map Fill |
| Trade session helper (same module or thin private helper) | Connect, place, cancel, query orders/deals/positions/accinfo; refuse REAL |
| `DeployedFund.broker` | Extend Literal to `"paper" \| "futu_sim"`; optional `acc_id` field when futu_sim |
| `deploy` / `tick._run` / `redo` | Construct the right broker; futu_sim redo gate as above |
| Tests | Mocked unit + wiring; optional OpenD integration behind env flag |

### Data flow (`place_order`)

1. Validate order (finite positive price, qty > 0) — same spirit as `SimBroker`.
2. Map ticker → `US.*`.
3. Submit limit order on SIMULATE: buy at `max(ref * 1.005, ref + 0.01)`, sell at `min(ref * 0.995, ref - 0.01)`.
4. Poll order/deal status until `FILLED_ALL` (≤30s, 0.5s sleep), or reject / partial / timeout → cancel if possible → **raise**.
5. Return `Fill` with bare ticker, full quantity, Futu average fill price.
6. Caller (`advance`) records fills into the ledger unchanged.

**Deploy:** Connect once; resolve/persist `acc_id`; require empty positions and `cash == spec.capital`; write `fund.yaml` with `broker: futu_sim` (no `broker.json`).

**Reads:** `position_list_query` / `accinfo_query` with `refresh_cache` as needed; strip `US.` for engine tickers; cash in USD.

**Rate limits:** Serialize orders within a session; respect OpenD place_order limit (~15 / 30s); on limit errors raise (tick fails → halt).

### Error handling

| Case | Behavior |
|------|----------|
| OpenD down / disconnect | raise → `tick_failed` → halt |
| REAL / wrong env | refuse at construction |
| Reject / timeout / partial | cancel best-effort → raise (no partial Fill) |
| Reconcile mismatch | raise; never auto-repair (existing rule) |
| redo with drifted Futu book | refuse redo |

### Testing

1. **Unit (mocked trade context):** code map, SIMULATE lock, filled → Fill, timeout → cancel + raise, positions/cash parse.
2. **Wiring:** `deploy(broker="futu_sim")` writes `fund.yaml`; tick selects `FutuSimBroker` under mock.
3. **Optional integration:** small SIMULATE order when OpenD + env flag set; skipped in default CI.

### Success criteria

1. `FutuSimBroker` passes protocol tests with mocks; REAL cannot be constructed.
2. Paper fund with `broker: futu_sim` runs `advance` against mocks end-to-end (reconcile → orders → fills → ledger).
3. Default `broker: paper` behavior and tests unchanged.
4. Docs/VISION note: paper may target Futu SIMULATE; live remains opt-in and out of this slice.

## Follow-ups (out of scope)

- `FutuLiveBroker` / REAL with unlock-in-GUI constraints.
- Automatic redo via compensating orders.
- Non-US markets.
- Shared connection pool with `FutuClient` quote context.
