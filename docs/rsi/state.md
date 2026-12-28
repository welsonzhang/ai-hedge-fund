# RSI State

> Updated by the RSI skill each cycle. Agents must read this before selecting work.

## current

_None — cycle 5 accepted (EW–momentum hybrid fixes 2025)._

## status

`idle`

## blocked

_None._

## next

1. CPCV / multi-fold robustness before paper promote.
2. Later: multi-factor or PEAD once an earnings source exists.

## last_pr

Branch `rsi/skill-scaffold` — push this cycle; `gh` still needs login for PR.

## last_accepted

| Field | Value |
|-------|-------|
| Slice | EW floor + hard-winner tilt (`tilt=0.5`) on us20 — 2025 fix |
| Mandate | `docs/rsi/mandates/sim-1m.yaml` · 120d · weekly · DD 35% |
| Universe | `docs/rsi/universes/us20.yaml` |
| Fund return | **+207.4%** |
| SPY | **+98.1%** |
| Excess | **+109.3%** |
| Sharpe | **1.26** |
| Max DD | **24.8%** |
| Final NAV | ~$3,073,920 |
| Beat SPY? | **yes** |
| vs prior hard-winner | 5y ~flat; **2025 fixed** (+8.3%→+20.2%); DD 25.5%→24.8% |
| Artifact | `~/.hedge-fund/research/sim-1m-2021-01-04-2025-12-31-20261229-000422.json` |

## walk_forward (hybrid tilt=0.5)

| Year | Fund | SPY | Excess | Beat? |
|------|------|-----|--------|-------|
| 2021 | +42.1% | +30.5% | +11.6% | yes |
| 2022 | −18.3% | −18.6% | +0.4% | yes |
| 2023 | +56.1% | +26.7% | +29.4% | yes |
| 2024 | +40.5% | +25.6% | +14.9% | yes |
| 2025 | +20.2% | +18.0% | +2.2% | **yes** |

## goal

Beat **SPY** over **~5y** and each calendar year on us20 when possible. Educational only. **Met** on last_accepted (5/5 years).

## prior_hard_winner

| Field | Value |
|-------|-------|
| Fund | **+207.4%** · 2025 **+8.3%** (missed SPY) · Max DD 25.5% |

## prior_champion_5name

| Field | Value |
|-------|-------|
| Fund | **+236.1%** · Sharpe 1.06 · Max DD 42.5% · 5 names |

## baseline

| Field | Value |
|-------|-------|
| Fund | **+4.6%** vs SPY **+98.1%** (L/S momentum, tight DD) |
