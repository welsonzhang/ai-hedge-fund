# RSI State

> Updated by the RSI skill each cycle. Agents must read this before selecting work.

## current

_None — cycle 4 accepted (hard-winner momentum)._

## status

`idle`

## blocked

_None._

## next

1. Fix **2025** underperformance vs SPY (both soft and hard-winner miss that year).
2. CPCV / multi-fold robustness before paper promote.
3. Later: multi-factor or PEAD once an earnings source exists.

## last_pr

Branch `rsi/skill-scaffold` — push this cycle; `gh` still needs login for PR.

## last_accepted

| Field | Value |
|-------|-------|
| Slice | Hard-winner momentum (zero weight if lookback ret ≤ 0) on us20 |
| Mandate | `docs/rsi/mandates/sim-1m.yaml` · 120d · weekly · DD 35% |
| Universe | `docs/rsi/universes/us20.yaml` |
| Fund return | **+207.4%** |
| SPY | **+98.1%** |
| Excess | **+109.4%** |
| Sharpe | **1.26** |
| Max DD | **25.5%** |
| Final NAV | ~$3,074,492 |
| Beat SPY? | **yes** |
| vs prior soft logistic | **+193.9% → +207.4%** (Sharpe ~flat, DD 22.1%→25.5%) |
| Artifact | `~/.hedge-fund/research/sim-1m-2021-01-04-2025-12-31-20261228-235826.json` |

## walk_forward (hard-winner, calendar years)

| Year | Fund | SPY | Excess | Beat? |
|------|------|-----|--------|-------|
| 2021 | +41.6% | +30.5% | +11.1% | yes |
| 2022 | −8.9% | −18.6% | +9.7% | yes |
| 2023 | +55.6% | +26.7% | +28.9% | yes |
| 2024 | +41.3% | +25.6% | +15.7% | yes |
| 2025 | +8.3% | +18.0% | −9.7% | **no** |

## goal

Beat **SPY** over **~5y** backtest, capital **$1,000,000**, data **Futu OpenD**. Educational only. **Met** on last_accepted.

## prior_champion_5name

| Field | Value |
|-------|-------|
| Universe | AAPL, MSFT, NVDA, GOOGL, AMZN |
| Fund return | **+236.1%** · Sharpe 1.06 · Max DD 42.5% |

## baseline

| Field | Value |
|-------|-------|
| Mandate | momentum L/S · 20% DD / 10% halve · 5 names |
| Fund return | **+4.6%** vs SPY **+98.1%** |
