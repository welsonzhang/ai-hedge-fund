# RSI State

> Updated by the RSI skill each cycle. Agents must read this before selecting work.

## current

_None — cycle 1 recorded; gate not met (still trails SPY)._

## status

`idle`

## blocked

_None._

## next

1. **Risk-cap drag diagnostic** — `halve_drawdown_pct` / `max_drawdown_pct` on `sim-1m` may be cutting exposure in bulls; loosen or disable for a 5y re-run before new alpha.
2. Widen universe (e.g. 20–50 liquid US names) while staying inside OpenD quota + disk cache.
3. Later: multi-factor or PEAD once an earnings source exists; CPCV/PBO before paper promote.

## last_pr

_None (pending commit)._

## last_slice

| Field | Value |
|-------|-------|
| Slice | Long-only soft momentum (logistic weights, no shorts) |
| Mandate | `sim-1m` · momentum long_only · weekly |
| Universe | AAPL, MSFT, NVDA, GOOGL, AMZN |
| Fund return | **+25.5%** |
| SPY | **+98.1%** |
| Excess | **-72.6%** |
| Sharpe | 0.46 |
| Max DD | 20.6% |
| Final NAV | ~$1,255,296 |
| vs prior L/S baseline | **better** (+25.5% vs +4.6%) |
| Beat SPY? | **no** |
| Artifact | `~/.hedge-fund/research/sim-1m-2021-01-04-2025-12-31-20261228-234635.json` |

## goal

Beat **SPY** over **~5y** backtest (`2021-01-04`→`2025-12-31` baseline window), capital **$1,000,000**, data **Futu OpenD**. Educational only.

## baseline

| Field | Value |
|-------|-------|
| Mandate | `sim-1m` · momentum L/S · weekly |
| Universe | AAPL, MSFT, NVDA, GOOGL, AMZN |
| Fund return | **+4.6%** |
| SPY | **+98.1%** |
| Excess | **-93.5%** |
| Sharpe | 0.15 |
| Max DD | 20.8% |
| Final NAV | ~$1,045,791 |
| Artifact | `~/.hedge-fund/research/sim-1m-2021-01-04-2025-12-31-20261228-234220.json` |
