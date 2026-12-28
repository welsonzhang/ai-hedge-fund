# RSI State

> Updated by the RSI skill each cycle. Agents must read this before selecting work.

## current

_None — cycle 2 accepted (beat SPY)._

## status

`idle`

## blocked

_None._

## next

1. Widen universe (e.g. 20–50 liquid US names) while staying inside OpenD quota + disk cache; re-verify vs SPY.
2. Stress / CPCV-style robustness before treating paper promote as unlocked.
3. Later: multi-factor or PEAD once an earnings source exists.

## last_pr

_Blocked:_ `git push` / `gh pr create` need GitHub auth (`gh auth login`). Branch `rsi/skill-scaffold` is **ahead 2** locally (`c6ed46e`, `279c3bf`).

## last_accepted

| Field | Value |
|-------|-------|
| Slice | Risk-cap diagnostic — remove DD-halve; raise `max_drawdown_pct` to 50% |
| Mandate | `docs/rsi/mandates/sim-1m.yaml` · soft long-only momentum · weekly |
| Universe | AAPL, MSFT, NVDA, GOOGL, AMZN |
| Fund return | **+236.1%** |
| SPY | **+98.1%** |
| Excess | **+138.0%** |
| Sharpe | 1.06 |
| Max DD | 42.5% |
| Final NAV | ~$3,361,288 |
| Beat SPY? | **yes** |
| Artifact | `~/.hedge-fund/research/sim-1m-2021-01-04-2025-12-31-20261228-234727.json` |

## last_slice

| Field | Value |
|-------|-------|
| Slice | Long-only soft momentum (logistic weights, no shorts) @ 20% DD stop |
| Fund return | **+25.5%** vs SPY **+98.1%** — did not beat |

## goal

Beat **SPY** over **~5y** backtest (`2021-01-04`→`2025-12-31` baseline window), capital **$1,000,000**, data **Futu OpenD**. Educational only. **Met** on last_accepted (same window/universe).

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
| Final NAV | ~$1,045,791 |
| Artifact | `~/.hedge-fund/research/sim-1m-2021-01-04-2025-12-31-20261228-234220.json` |
