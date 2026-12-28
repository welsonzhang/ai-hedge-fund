# RSI State

> Updated by the RSI skill each cycle. Agents must read this before selecting work.

## current

_None — cycle 3 accepted (wider universe + longer lookback)._

## status

`idle`

## blocked

_None._

## next

1. Stress / CPCV-style robustness (walk-forward / holdout years) before paper promote.
2. Later: multi-factor or PEAD once an earnings source exists.
3. Optional: top-k concentration overlay if absolute return must reclaim the 5-name peak.

## last_pr

Branch `rsi/skill-scaffold` — push after this cycle; `gh` may still need login for PR create.

## last_accepted

| Field | Value |
|-------|-------|
| Slice | Widen to us20 + momentum lookback 60→120; DD cap 50%→35% |
| Mandate | `docs/rsi/mandates/sim-1m.yaml` |
| Universe | `docs/rsi/universes/us20.yaml` (20 liquid US large-caps) |
| Fund return | **+193.9%** |
| SPY | **+98.1%** |
| Excess | **+95.8%** |
| Sharpe | **1.27** |
| Max DD | **22.1%** |
| Final NAV | ~$2,938,906 |
| Beat SPY? | **yes** |
| vs prior 5-name absolute (+236%) | lower return; **better Sharpe/DD** (was 1.06 / 42.5%) |
| Artifact | `~/.hedge-fund/research/sim-1m-2021-01-04-2025-12-31-20261228-235302.json` |

## last_slice

| Field | Value |
|-------|-------|
| Slice | us20 weekly @ 60d lookback (pre-120d) |
| Fund return | **+193.3%** · Sharpe 1.28 · Max DD 29.4% |

## goal

Beat **SPY** over **~5y** backtest, capital **$1,000,000**, data **Futu OpenD**. Educational only. **Met** on last_accepted (us20). Prefer risk-adjusted progress when absolute return trades off vs a concentrated 5-name book.

## prior_champion_5name

| Field | Value |
|-------|-------|
| Universe | AAPL, MSFT, NVDA, GOOGL, AMZN |
| Fund return | **+236.1%** · SPY +98.1% · Sharpe 1.06 · Max DD 42.5% |
| Artifact | `~/.hedge-fund/research/sim-1m-2021-01-04-2025-12-31-20261228-234727.json` |

## baseline

| Field | Value |
|-------|-------|
| Mandate | `sim-1m` · momentum L/S · weekly · 20% DD / 10% halve |
| Universe | AAPL, MSFT, NVDA, GOOGL, AMZN |
| Fund return | **+4.6%** |
| SPY | **+98.1%** |
| Excess | **-93.5%** |
| Sharpe | 0.15 |
| Max DD | 20.8% |
| Artifact | `~/.hedge-fund/research/sim-1m-2021-01-04-2025-12-31-20261228-234220.json` |
