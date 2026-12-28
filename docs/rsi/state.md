# RSI State

> Updated by the RSI skill each cycle. Agents must read this before selecting work.

## current

_None — cycle 6 accepted (CPCV/PBO validation gate scaffold + us20 report)._

## status

`idle`

## blocked

_None._

## next

1. Broader trial grid for meaningful PBO (more distinct alphas / params), or research-lab wiring.
2. Later: multi-factor or PEAD once an earnings source exists.
3. Paper promote remains human-gated (VISION).

## last_pr

Branch `rsi/skill-scaffold` — push this cycle; `gh` still needs login for PR.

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
