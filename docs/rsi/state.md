# RSI State

> Updated by the RSI skill each cycle. Agents must read this before selecting work.

## current

_None — quality long-hold 5y verify recorded (not promoted)._

## status

`idle`

## blocked

_None._

## next

1. Broader trial grid for meaningful PBO (more distinct alphas / params), or research-lab wiring.
2. Later: multi-factor or PEAD once an earnings source exists.
3. Paper promote remains human-gated (VISION). Quality long-hold beats SPY but not the momentum champion or us20 buy-hold — do not promote.

## last_pr

Branch `rsi/skill-scaffold` — local commits; do not merge. `gh` still needs login for PR.

## last_quality_verify

| Field | Value |
|-------|-------|
| Slice | Quality long-hold (rules-only, `HEDGE_FUND_QUALITY_LLM=off`) on **us50**, quarterly, Futu OpenD |
| Window | **2021-01-04 → 2025-12-31** (1255 sessions, 20 rebalances) |
| Fund return | **+171.2%** vs SPY **+98.1%** (excess **+73.1%**) |
| Sharpe / Max DD | **1.12** / **31.0%** |
| vs momentum hybrid | Trails us20 tilt=0.5 **+207.4%** |
| vs us20 buy-hold | Trails **~+235%** |
| Walk-forward vs SPY | **4/5** years (miss 2022: **−23.4%** vs SPY **−18.2%**) |
| 2024 smoke (isolated) | **+35.9%** vs SPY **+25.6%** · Sharpe 2.35 · Max DD 7.5% |
| Artifact | `~/.hedge-fund/research/sim-1m-quality-2021-01-04-2025-12-31-20261229-010822.json` |

## last_accepted

| Field | Value |
|-------|-------|
| Slice | Validation gate: CPCV + PBO library; us20 tilt-grid report |
| Code | `hedge_fund/validation/{cpcv,pbo,returns,gate}.py` |
| Champion | `tilt_0.5` (EW–momentum hybrid) |
| CPCV | 5 groups × leave-2-out → **10 paths**; purge/embargo = 5 |
| **Champion OOS beat-SPY** | **10/10 (100%)** · median OOS excess **+23.3%** |
| PBO (tilt grid 0/0.3/0.5/0.7/1.0) | **90%** — trials near-collinear; not a SPY-gate fail |
| Artifact | `~/.hedge-fund/research/validation-gate-us20-tilts-20261229.json` |

## prior_alpha_champion

| Field | Value |
|-------|-------|
| Slice | EW–momentum hybrid tilt=0.5 on us20 |
| Fund return | **+207.4%** vs SPY **+98.1%** · Sharpe 1.26 · Max DD 24.8% |
| Walk-forward | **5/5** calendar years beat SPY |

## goal

Beat **SPY** on ~5y us20; validation gate required before paper promote. Educational only.

## baseline

| Field | Value |
|-------|-------|
| Fund | **+4.6%** vs SPY **+98.1%** (L/S momentum, tight DD) |
