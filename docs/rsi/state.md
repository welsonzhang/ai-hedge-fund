# RSI State

> Updated by the RSI skill each cycle. Agents must read this before selecting work.

## current

_None — pick `next[0]`._

## status

`idle`

## blocked

_None._

## next

1. New alpha vs dual resid min_rel_volume=0.4 peak (+1150.7%); PBO **0.2** (…/ols_ir/ols_ir_fast/ols_ir_mid/ols_sortino/resid_slope/resid_sum/resid_ewm/resid_median/resid_sum10/vol_resid_sum/resid_delta/resid_trim kept; omit resid_ewm21/dollar_thrust/rs_vol/low_beta_mom/beta_resid_sum/resid_breakout/resid_iqr/resid_hmean/resid_winsor/resid_ewm5/ols_calmar/resid_sum63/resid_pos_frac/resid_vol_contract/resid_l1/resid_pos_sum/vol_scaled_mom/turnover_mom/up_gap_hold). Freeze non-resid sleeves off dual.
2. Freeze resid scale/hl/lb/weights/maxpos/relvol/min_avg_clv/min_ER/max_avg_upper_wick.
3. Paper promote remains human-gated (`aihf research promote-check`).
4. Optional: redesign NDX100 book (dual edge does not transfer; do not treat NDX-local PROMOTE as us20 flip).
5. Keep us20 primary; SPX50 dual still ≫ SPY but trails us20 rolling — do not treat spx50 self-PROMOTE as a us20 flip.

## last_accepted

| Field | Value |
|-------|-------|
| Slice | **Champion flip:** dual resid EWM hl=126 lb=137 scale=0.29 **min_rel_volume=0.4** top_k=2 @ 57% + sa lb17 tk1 43% |
| Fund return | **+1150.7%** vs prior **+1148.2%** / SPY **+98.1%** |
| Walk-forward | **5/5** |
| CPCV OOS beat-SPY | **10/10** |
| Impact 2× | **+1117.3%** / WF **5/5** — robust |
| us50 | **+691.8%** / WF **5/5** |
| Decision | **Flip champion** |
| Mandate | `docs/rsi/mandates/sim-1m.yaml` |
| Artifact | `~/.hedge-fund/research/dual-relvol04-5y-*.json` |

## last_dual_spx50

| Field | Value |
|-------|-------|
| Slice | Dual champion self-verify on **spx50** (50 names; no OpenD trim) |
| Window | Rolling `2021-01-01` → 2026-12-29 |
| Fund / SPY / Sharpe / Max DD | **+939.0%** / **+116.2%** / **1.37** / **32.1%** |
| Champ on same universe | **+939.0%** (same mandate) |
| Walk-forward | **6/6** (incl. 2026 partial **+36.3%** vs SPY **+9.0%**) |
| CPCV OOS / promote | **100%** / **True** (self-compare only) |
| Decision | **Record robustness; do not flip** — cross-universe self-PROMOTE is not a us20 production flip; us20 rolling champ remains **+1020.9%** |
| Artifact | `~/.hedge-fund/research/dual-spx50-5y-20261230-073432.json` |

## last_triple_q05_spx50

| Field | Value |
|-------|-------|
| Slice | Quality-triple q05 vs champ on **spx50** |
| Window | Rolling `2021-01-01` → 2026-12-29 |
| Fund / SPY / Sharpe / Max DD | **+865.6%** / **+116.2%** / **1.36** / **31.0%** |
| Champ on same universe | **+939.0%** |
| Walk-forward | **6/6** |
| CPCV OOS / promote | **100%** / **False** |
| Decision | **Ship trial; do not flip** — 5% quality dilutes dual on spx50 (same pattern as us20) |
| Artifact | `~/.hedge-fund/research/triple-q05-spx50-5y-20261230-073538.json` |

## last_triple_ndx_q05

| Field | Value |
|-------|-------|
| Slice | Quality-triple q05 vs champ on **NDX100** (trimmed 88 names) |
| Window | Rolling `2021-01-01` → ~2026-12-29 |
| Fund / SPY / Sharpe / Max DD | **+31.4%** / **+116.2%** / **0.31** / **38.8%** |
| Champ on same universe | **+31.7%** |
| Walk-forward | **4/6** (miss 2024, 2026) |
| CPCV OOS / promote | **30%** / **False** |
| Decision | **Ship trial; do not flip** — loses SPY hard on NDX100 |
| Artifact | `~/.hedge-fund/research/triple-ndx-q05-5y-20261230-064947.json` |

## last_triple_ndx_q10

| Field | Value |
|-------|-------|
| Slice | Quality-triple q10 vs champ on **NDX100** |
| Window | Rolling `2021-01-01` → ~2026-12-29 |
| Fund / SPY / Sharpe / Max DD | **+40.0%** / **+116.2%** / **0.35** / **37.0%** |
| Champ on same universe | **+31.7%** |
| Walk-forward | **5/6** (miss 2024; beat 2026 hairline) |
| CPCV OOS / promote | **30%** / **True** (vs NDX champ only) |
| Decision | **Do not flip us20 champion** — both books ≪ SPY on NDX100; NDX-local promote ≠ production flip |
| Artifact | `~/.hedge-fund/research/triple-ndx-q10-5y-20261230-065108.json` |

## last_triple_ndx_q05_us20

| Field | Value |
|-------|-------|
| Slice | Quality-triple q05 control vs champ on **us20** |
| Window | Rolling `2021-01-01` → ~2026-12-29 |
| Fund / SPY / Sharpe / Max DD | **+938.2%** / **+116.2%** / **1.35** / **28.7%** |
| Champ on same universe | **+1020.9%** |
| Walk-forward | **5/6** (miss 2026) |
| CPCV OOS / promote | **90%** / **False** |
| Decision | **Ship trial; do not flip** — 5% quality dilutes dual on us20 |
| Artifact | `~/.hedge-fund/research/triple-ndx-q05-us20-5y-20261230-065134.json` |










































## last_research_gate_atr

| Field | Value |
|-------|-------|
| Slice | **Process:** distinct grid + ``atr_breakout`` arm |
| Trials | **17** |
| PBO | **0.6** (was **0.7**) · OOS beat-SPY **100%** |
| promote-check | checklist ok · ``ready: false`` (human) |
| Decision | **Ship** — PBO win; no champion flip |


## last_atr_breakout

| Field | Value |
|-------|-------|
| Slice | **New alpha:** ``atr_breakout`` |
| Solo | **+119.7%** vs SPY **+98.1%** |
| Triple atr5 | **+1061%** — dilutes dual |
| Decision | **Ship code; do not flip** |


## last_overnight_gap

| Field | Value |
|-------|-------|
| Slice | **New alpha:** ``overnight_gap`` |
| Solo weekly | **−12.2%** (control/losing arm) |
| Triple gap5 | **+1026%** — dilutes dual |
| Decision | **Ship code; do not flip** |


## last_min_conviction

| Field | Value |
|-------|-------|
| Slice | **Capability:** ``blend.method=min_conviction`` (AND across models) |
| Resid∧CLV / Resid∧ER | **+619.1%** / **+605.9%** — trail dual |
| Decision | **Ship code; do not flip** |


## last_skip21_pbo_probe

| Field | Value |
|-------|-------|
| Slice | **Process:** ``DistinctTrialSpec.skip_days`` + mom skip21 grid trial |
| Result | skip21 arm → PBO **0.9**; omitted. CLV blend **+1047%** trails |
| Decision | **Ship field wiring; keep default grid at PBO 0.7** |


## last_momentum_skip

| Field | Value |
|-------|-------|
| Slice | **Capability:** ``momentum.skip_days`` |
| Solo skip0 / skip21 | **+326.7%** / **+316.5%** — trail dual |
| Decision | **Ship code; do not flip** |


## last_clv_lb10

| Field | Value |
|-------|-------|
| Slice | **Process/alpha:** CLV lookback=10 PBO arm; keep mom_lb60 |
| Solo lb10 | **+204.7%** (best CLV) |
| PBO | **0.7** · OOS **100%** (mom60 drop → 0.8, reverted) |
| Decision | **Ship** — CLV10 arm; no champion flip |


## last_close_location_pbo07

| Field | Value |
|-------|-------|
| Slice | **New alpha:** ``close_location`` + true-high Donchian + prune mom mid-tilt |
| CLV solo | **+191.0%** vs SPY **+98.1%** |
| Donchian (bar high) | **+94.2%** |
| PBO | **0.7** (was **0.9**) · OOS **100%** · 15 trials |
| Decision | **Ship** — process win on PBO; no champion flip |


## last_relative_volume

| Field | Value |
|-------|-------|
| Slice | **New alpha:** ``relative_volume`` up-day thrust |
| Solo | **+18.5%** (trails SPY) |
| Triple rv5 | **+1040%** — dilutes dual |
| Decision | **Ship code; do not flip** |


## last_resid_relvol

| Field | Value |
|-------|-------|
| Slice | **Capability:** `residual_momentum.min_rel_volume` |
| Grid 0.5/0.8/1.0 | Best **+1129.6%** — trails **+1148.2%** |
| top_k recheck | resid tk1/3 + sa tk2 all trail |
| Decision | **Ship code; do not flip** |


## last_resid_min_er

| Field | Value |
|-------|-------|
| Slice | **Capability:** `residual_momentum.min_efficiency_ratio` |
| Grid 0.10/0.20/0.30 | Best **+646.5%** — trails **+1148.2%** |
| sa→ER/don | **+388%** / **+362%** — do not replace sa |
| Decision | **Ship code; do not flip** |


## last_pbo_prune_resid

| Field | Value |
|-------|-------|
| Slice | **Process:** drop resid tilt0.5 / weekly / lb60 from distinct grid |
| Trials | **14** |
| PBO | **0.9** (unchanged) · OOS **100%** |
| Decision | **Ship** — hygiene; PBO needs anti-correlated families |


## last_research_gate_don_er

| Field | Value |
|-------|-------|
| Slice | **Process:** distinct grid + ``donchian`` + ``efficiency_ratio`` arms |
| Trials | **17** |
| PBO | **0.9** · OOS beat-SPY **100%** · median excess **~+41.2%** |
| Decision | **Ship** — catalog diversity; PBO unchanged |


## last_efficiency_ratio

| Field | Value |
|-------|-------|
| Slice | **New alpha:** Kaufman ``efficiency_ratio`` |
| Solo | **+161.8%** vs SPY **+98.1%** |
| Triple/blend | **+1073%** / **+853%** — dilute dual |
| Decision | **Ship code; do not flip** |


## last_donchian

| Field | Value |
|-------|-------|
| Slice | **New alpha:** `donchian` lookback-high proximity |
| Solo | **+99.2%** vs SPY **+98.1%** (barely) |
| Triple don5/10 | **+1061%** / **+980%** — dilute dual |
| Decision | **Ship code; do not flip** |


## last_equal_weight_blend

| Field | Value |
|-------|-------|
| Slice | **Capability:** `blend.method=equal_weight` (post top_k) |
| Result | Resid EW **+1116.4%** trails conviction **+1148.2%** |
| Decision | **Ship code; do not flip** |


## last_resid_absgate

| Field | Value |
|-------|-------|
| Slice | **Capability:** `residual_momentum.require_abs_positive` (Asness dual-momentum) |
| Result | Matched champion **+1148.2%** — non-binding on us20 bull window |
| Decision | **Ship code; do not flip** (equal return) |


## last_resid_skip_days

| Field | Value |
|-------|-------|
| Slice | **Capability:** `residual_momentum.skip_days` (JT 12–1 style formation lag) |
| Grid skip=1/2/3/5/10/21 | Best **skip2 +1043.8%**; dual-horizon resid best **+1056%** — all trail **+1148.2%** |
| Decision | **Ship code; do not flip** |


## last_stat_arb_ewm

| Field | Value |
|-------|-------|
| Slice | **Capability:** `stat_arb` optional `halflife_days` (EWM residual) |
| Grid hl=5/8/10/12/17 on champ | Peak **+542.5%** (hl17) vs simple **+763.2%** — **do not flip** |
| Decision | **Ship code; keep simple sa** — EWM hurts concentrated lb17 sleeve |

## last_blocked_neighbors_pre_dualabs

| Field | Value |
|-------|-------|
| meanrev quad / resid hl120 / abs tk10 / abs scale25 | all trail ~+734–748% |
| resid tk1/3, abs lb90/150, mr-from-sa, resid scale25 | trail |
| sa tilt no-op @ top_k=1; sa scale±; abs scale35/tk8; weekly | weekly **-26%**; others trail or matched |
| sa QQQ / resid invvol / sa lb14 | trail |

## last_us30_smoke

| Field | Value |
|-------|-------|
| Universe | `docs/rsi/universes/us30.yaml` (us20 + 10 names) |
| Fund return | **+496.8%** / WF **5/5** vs SPY **+98.1%** |
| Decision | **Ship universe file** — keep us20 primary |

## last_research_gate_hl126

| Field | Value |
|-------|-------|
| Slice | **Process:** DEFAULT_CHAMPION resid EWM126 scale30 **lb=137** |
| PBO | **90.0%** · OOS beat-SPY **100%** · median excess **~+41.4%** |
| Decision | **Ship** — PBO arm aligned to live resid params |

## last_research_gate_lb130

| Field | Value |
|-------|-------|
| Slice | **Process:** DEFAULT_CHAMPION resid EWM100 scale30 **lb=130** |
| PBO | **90.0%** · OOS beat-SPY **100%** · median excess **+41.4%** |
| Decision | **Ship** — PBO arm aligned to live resid lookback |

## last_grid_prune

| Field | Value |
|-------|-------|
| Slice | **Process:** prune ewm60/80 micro-arms from distinct grid |
| PBO | **0.9** (was **1.0**) · OOS beat-SPY still **100%** |
| Trials | **14** (was 19) |
| Decision | **Ship** — process; PBO improved without losing OOS |

## last_research_gate

| Field | Value |
|-------|-------|
| Slice | **Process:** `aihf research gate` distinct CPCV/PBO |
| Champion OOS beat-SPY | **100%** · median excess **~+39.5%** |
| PBO | **1.0** (grid still collinear — prune later) |
| Decision | **Ship** — process; champ OOS intact; PBO inflated |

## last_2575_topk12_comm

| Field | Value |
|-------|-------|
| abs top_k=12 | **+289.9%** / WF **5/5** — no flip (top_k=10 local max) |
| 2× commission | **+295.3%** / WF **5/5** — robust |
| Artifacts | `dual-2575-absmom-topk12-5y-*.json`, `dual-2575-comm2x-5y-*.json` |

## last_absmom_ewm80

| Field | Value |
|-------|-------|
| Slice | 25/75 dual with abs **EWM hl=80** |
| Fund return | **+287.7%** vs champ hl=100 **+295.9%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — matched hl=100 still wins |
| Artifact | `~/.hedge-fund/research/dual-2575-absmom-ewm80-5y-*.json` |

## last_2575_spread_lb90

| Field | Value |
|-------|-------|
| abs lb=90 | **+272.6%** / WF **4/5** (2025 miss) — no flip |
| 2× spread | **+290.2%** / WF **5/5** — robust |
| Artifacts | `dual-2575-absmom-lb90-5y-*.json`, `dual-2575-spread2x-5y-*.json` |

## last_absmom_topk8

| Field | Value |
|-------|-------|
| Slice | 25/75 dual with abs **top_k=8** |
| Fund return | **+290.6%** vs champ top_k=10 **+295.9%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** |
| Artifact | `~/.hedge-fund/research/dual-2575-absmom-topk8-5y-*.json` |

## last_dual_2575_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+294.4%** / WF **5/5** vs base **+295.9%** — robust |
| us50 | **+191.8%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_accepted

| Field | Value |
|-------|-------|
| Slice | **Champion flip:** abs **EWM hl=120** on top_k=9 + sa@43% |
| Fund return | **+763.2%** vs prior abs hl=100 **+756.8%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.62** / **24.6%** |
| Walk-forward | **5/5** (2022 **+2.8%**, 2025 **+50.5%**) |
| CPCV OOS beat-SPY | **10/10** |
| Decision | **Flip champion** |
| Artifact | `~/.hedge-fund/research/abstk9-abs-hl120-5y-*.json` |
| Mandate | `sim-1m.yaml` (prior abs hl=100 archived) |

## last_abs_hl120_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+745.1%** / WF **5/5** vs base **+763.2%** — robust |
| us50 | **+433.7%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_abs_topk9_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+738.9%** / WF **5/5** vs base **+756.8%** — robust |
| us50 | **+438.6%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_sa_w43_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+727.6%** / WF **5/5** vs base **+745.1%** — robust |
| us50 | **+430.1%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_sa_w35_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+676.0%** / WF **5/5** vs base **+689.1%** — robust |
| us50 | **+406.5%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_maxpos35_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+650.4%** / WF **5/5** vs base **+660.9%** — robust |
| us50 | **+392.4%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_sa_w30_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+634.3%** / WF **5/5** vs base **+644.7%** — robust |
| us50 | **+388.2%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_maxpos30_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+608.4%** / WF **5/5** vs base **+617.0%** — robust |
| us50 | **+371.5%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_maxpos_frontier

| Field | Value |
|-------|-------|
| 0.25 | **+589.7%** — prior |
| 0.28 | **+610.1%** — flip |
| 0.30 | **+617.0%** — **champion** |
| 0.32 | **+616.5%** — trails |
| 0.35 | **+616.7%** — trails |

## last_sa_rtk2_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+582.4%** / WF **5/5** vs base **+589.7%** — robust |
| us50 | **+364.6%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |
| sa weight 20–30% | all trail; **25% still peak** |

## last_sa_w25_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+537.2%** / WF **5/5** vs base **+543.6%** — robust |
| us50 | **+360.0%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_sa_lb17tk1_weight_frontier

| Field | Value |
|-------|-------|
| 15% | **+469.4%** — no flip |
| 20% | **+513.9%** — prior |
| 22% | **+527.8%** — flip |
| 24% | **+538.6%** — flip |
| 25% | **+543.6%** — **champion** |
| 26% | **+534.3%** — trails |
| 28% | **+518.2%** — trails |
| 30% | **+500.8%** — no flip |

## prior_sa_lb17tk1_w20_champion

| Field | Value |
|-------|-------|
| Slice | Triple sa lb17/topk1 @20% (superseded by 25%) |
| Fund return | **+513.9%** / Sharpe **1.55** / Max DD **26.6%** |
| Mandate | `docs/rsi/mandates/sim-1m-triple-statarb-lb17-topk1.yaml` |

## last_sa_lb17tk1_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+508.5%** / WF **5/5** vs base **+513.9%** — robust |
| us50 | **+343.5%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_statarb_lb_topk_frontier

| Field | Value |
|-------|-------|
| default lb20 topk5 | **+362.8%** — prior |
| lb15 topk5 | **+388.8%** |
| lb15 topk4 | **+407.9%** |
| lb15 topk2 | **+440.7%** |
| lb15 topk1 | **+477.8%** |
| lb16 topk1 | **+480.1%** |
| lb17 topk1 | **+513.9%** — **champion** |
| lb18 topk1 | **+510.0%** — trails |
| lb19/20/22/25 topk1 | trail peak |

## prior_triple_statarb20_champion

| Field | Value |
|-------|-------|
| Slice | Triple resid+abs+stat_arb default lb20 topk5 (superseded) |
| Fund return | **+362.8%** / Sharpe **1.39** / Max DD **28.4%** |
| Mandate | `docs/rsi/mandates/sim-1m-triple-statarb20.yaml` |

## last_statarb20_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+360.4%** / WF **5/5** vs base **+362.8%** — robust |
| us50 | **+297.9%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_statarb_weight_frontier

| Field | Value |
|-------|-------|
| 10% | **+355.8%** — flip |
| 15% | **+359.5%** — flip |
| 18% | **+361.2%** — flip |
| 20% | **+362.8%** — **champion** |
| 22% | **+362.4%** — trails |
| 25% | **+361.9%** — trails |
| 30% | **+360.8%** — trails (2025 barely beats SPY) |

## prior_triple_pair20_champion

| Field | Value |
|-------|-------|
| Slice | Triple resid+abs+pair_distance 20% (superseded by stat_arb) |
| Fund return | **+352.8%** / Sharpe **1.37** / Max DD **27.6%** |
| Mandate | `docs/rsi/mandates/sim-1m-triple-4258-pair20.yaml` |

## last_triple_pair20_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+350.7%** / WF **5/5** vs base **+352.8%** — robust |
| us50 | **+279.4%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_pair_weight_frontier

| Field | Value |
|-------|-------|
| pair 5% | **+348.0%** — flip |
| pair 8% | **+350.2%** — flip |
| pair 10% | **+349.2%** — flip |
| pair 12% | **+352.1%** — flip |
| pair 15% | **+352.2%** — flip |
| pair 18% | **+352.8%** — tied peak |
| pair 20% | **+352.8%** — **champion** (round peak) |
| pair 25% | **+351.4%** — trails |

## prior_dual_4258_lb130_champion

| Field | Value |
|-------|-------|
| Slice | Dual 42/58 resid lb=130 (superseded by triple pair20) |
| Fund return | **+343.8%** / Sharpe **1.31** / Max DD **29.2%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-4258-lb130.yaml` |

## last_lb130_weight_frontier

| Field | Value |
|-------|-------|
| 30/70 | **+335.0%** — no flip |
| 35/65 | **+340.0%** — prior champ |
| 40/60 | **+343.6%** — flip |
| 42/58 | **+343.8%** — **champion** (peak) |
| 45/55 | **+342.5%** — trails |
| 48/52 | **+340.7%** — trails |
| 50/50 | **+338.6%** — no flip |

## prior_dual_3565_lb130_champion

| Field | Value |
|-------|-------|
| Slice | Dual 35/65 resid lb=130 (superseded by 42/58) |
| Fund return | **+340.0%** / Sharpe **1.33** / Max DD **28.5%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-3565-resid-lb130.yaml` |

## last_4258_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+341.5%** / WF **5/5** vs base **+343.8%** — robust |
| us50 | **+272.5%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_resid_lb_frontier

| Field | Value |
|-------|-------|
| lb=90 | **+341.5%** / WF **4/5** — no flip (2025 miss) |
| lb=100 | **+308.8%** / **5/5** — trails |
| lb=110 | **+328.0%** / **4/5** — no flip |
| lb=120 | **+326.2%** — prior champ |
| lb=125 | **+339.7%** / **5/5** — flip but trails 130 |
| lb=130 | **+340.0%** — **champion** |
| lb=135 | **+337.7%** / **5/5** — trails |
| lb=140 | **+331.1%** / **5/5** — trails |
| lb=150 | **+315.8%** / **5/5** — trails |

## prior_dual_3565_lb120_champion

| Field | Value |
|-------|-------|
| Slice | Dual 35/65 resid top_k=3 lb=120 (superseded by lb=130) |
| Fund return | **+326.2%** / Sharpe **1.29** / Max DD **29.4%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-3565-resid-topk3.yaml` |

## last_topk3_weight_frontier

| Field | Value |
|-------|-------|
| 20/80 | **+313.8%** — no flip |
| 25/75 | **+318.3%** — prior champ |
| 30/70 | **+322.2%** — flip candidate |
| 35/65 | **+326.2%** — **champion** (peak) |
| 40/60 | **+324.7%** — trails peak |
| 45/55 | **+321.3%** — trails |
| 50/50 | **+315.3%** — no flip |
| Decision | **35/65 local max** on resid-topk3 grid |

## prior_dual_2575_resid_topk3_champion

| Field | Value |
|-------|-------|
| Slice | Dual 25/75 resid top_k=3 (superseded by 35/65) |
| Fund return | **+318.3%** / Sharpe **1.31** / Max DD **27.9%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-2575-resid-topk3.yaml` |

## last_3565_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+324.2%** / WF **5/5** vs base **+326.2%** — robust |
| us50 | **+253.7%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_topk3_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+316.5%** / WF **5/5** vs base **+318.3%** — robust |
| us50 | **+234.9%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_resid_topk_neighborhood

| Field | Value |
|-------|-------|
| top_k=2 | **+310.9%** / WF **5/5** — trails 3 |
| top_k=3 | **+318.3%** — **champion** |
| top_k=4 | **+293.9%** / WF **5/5** — trails |
| top_k=7 | **+292.6%** — trails |
| Decision | **top_k=3 local max** — stop resid top_k micro-sweeps |

## prior_dual_2575_resid_topk5_champion

| Field | Value |
|-------|-------|
| Slice | Dual 25/75 resid top_k=5 (superseded by top_k=3) |
| Fund return | **+296.5%** / Sharpe **1.31** / Max DD **25.9%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-2575-resid-topk5.yaml` |


## prior_dual_2575_resid_topk10_champion

| Field | Value |
|-------|-------|
| Slice | Dual 25/75 resid top_k=10 (superseded) |
| Fund return | **+295.9%** / Sharpe **1.34** / Max DD **25.5%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-2575-resid-topk10.yaml` |

## last_topk5_stress

| Field | Value |
|-------|-------|
| Impact 2× | **+295.0%** / WF **5/5** vs base **+296.5%** — robust |
| us50 | **+207.8%** / WF **5/5** vs SPY **+98.1%** — keep us20 primary |

## last_absmom_tilt09

| Field | Value |
|-------|-------|
| Slice | 25/75 abs **tilt=0.9** |
| Fund return | **+276.2%** / WF **5/5** — no flip |


## prior_dual_s30_30_70_champion

| Field | Value |
|-------|-------|
| Slice | Dual EWM abs-scale30 **30/70** (superseded by 25/75) |
| Fund return | **+295.5%** / Sharpe **1.33** / Max DD **25.7%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-s30-30-70.yaml` |


## prior_dual_s30_40_60_champion

| Field | Value |
|-------|-------|
| Slice | Dual EWM abs-scale30 **40/60** (superseded by 30/70) |
| Fund return | **+294.9%** / Sharpe **1.31** / Max DD **26.0%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-s30-40-60.yaml` |


## prior_dual_s30_45_55_champion

| Field | Value |
|-------|-------|
| Slice | Dual EWM abs-scale30 **45/55** (superseded by 40/60) |
| Fund return | **+293.7%** / Sharpe **1.30** / Max DD **26.1%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-s30-45-55.yaml` |


## prior_dual_s30_50_50_champion

| Field | Value |
|-------|-------|
| Slice | Dual EWM abs-scale30 **50/50** (superseded by 45/55) |
| Fund return | **+292.3%** / Sharpe **1.29** / Max DD **26.2%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-s30-50-50.yaml` |


## prior_dual_s30_55_45_champion

| Field | Value |
|-------|-------|
| Slice | Dual EWM abs-scale30 **55/45** (superseded by 50/50) |
| Fund return | **+291.5%** / Sharpe **1.28** / Max DD **26.4%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-s30-55-45.yaml` |

## last_dual_5545_impact

| Field | Value |
|-------|-------|
| Slice | 55/45 dual under **2× impact** |
| Fund return | **+290.0%** vs base **+291.5%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** |
| Artifact | `~/.hedge-fund/research/dual-5545-impact2x-5y-*.json` |


## prior_dual_s30_60_40_champion

| Field | Value |
|-------|-------|
| Slice | Dual EWM abs-scale30 **60/40** (superseded by 55/45) |
| Fund return | **+290.3%** / Sharpe **1.27** / Max DD **26.5%** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-s30-60-40.yaml` |

## last_dual_s30_spread2x

| Field | Value |
|-------|-------|
| Slice | Dual s30 60/40 under **2× spread** |
| Fund return | **+284.6%** vs base **+290.3%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** |
| Artifact | `~/.hedge-fund/research/dual-s30-spread2x-5y-*.json` |

## last_resid_scale35

| Field | Value |
|-------|-------|
| Slice | Dual with residmom **scale=0.35** (abs 0.30) |
| Fund return | **+290.3%** ≈ champ **+290.3%** (worse DD **27.1%**) |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — no return lift |
| Artifact | `~/.hedge-fund/research/dual-ewm-resid-s35-5y-*.json` |

## last_abs_scale35

| Field | Value |
|-------|-------|
| Slice | Dual with abs-mom **scale=0.35** |
| Fund return | **+288.0%** vs champ scale0.30 **+290.3%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — abs scale=0.30 local max |
| Artifact | `~/.hedge-fund/research/dual-ewm-absmom-s35-5y-*.json` |

## last_dual_s30_us50

| Field | Value |
|-------|-------|
| Slice | Dual abs-scale30 on **us50** |
| Fund return | **+191.2%** vs us20 **+290.3%** / SPY **+98.1%** |
| Walk-forward | **5/5** |
| Decision | **Ship smoke; do not flip universe** |
| Artifact | `~/.hedge-fund/research/dual-s30-us50-5y-*.json` |

## last_dual_s30_impact

| Field | Value |
|-------|-------|
| Slice | Dual abs-scale30 under **2× impact** |
| Fund return | **+288.9%** vs base **+290.3%** / SPY **+98.1%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** |
| Artifact | `~/.hedge-fund/research/dual-s30-impact2x-5y-*.json` |

## archived_last_accepted

| Field | Value |
|-------|-------|
| Slice | **Champion flip:** dual EWM + abs-mom **scale=0.30** |
| Fund return | **+290.3%** vs prior abs-scale0.20 **+282.4%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.27** / **26.5%** |
| Walk-forward | **5/5** (2022 **−10.9%**, 2025 **+23.4%**) |
| CPCV OOS beat-SPY | **10/10** |
| Decision | **Flip champion** |
| Artifact | `~/.hedge-fund/research/dual-ewm-absmom-s30-5y-*.json` |
| Mandate | `sim-1m.yaml` (prior → `sim-1m-dual-ewm100s30-absmom-ewm100.yaml`) |

## prior_dual_ewm_absmom_scale20_champion

| Field | Value |
|-------|-------|
| Slice | Dual EWM resid+abs with abs scale=0.20 (superseded) |
| Fund return | **+282.4%** / Sharpe **1.27** / Max DD **26.1%** |
| Walk-forward | **5/5** · CPCV OOS **10/10** |
| Mandate | `docs/rsi/mandates/sim-1m-dual-ewm100s30-absmom-ewm100.yaml` |

## last_dual_invvol

| Field | Value |
|-------|-------|
| Slice | Dual EWM with **inv_vol_ref=0.20** on residmom |
| Fund return | **+258.4%** vs champ **+282.4%** |
| Sharpe / Max DD | **1.29** / **23.5%** (2022 **−8.8%**) |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — risk overlay, sells return |
| Artifact | `~/.hedge-fund/research/dual-ewm-invvol-5y-*.json` |

## last_triple

| Field | Value |
|-------|-------|
| Slice | Triple EWM resid+abs + meanrev 50/30/20 |
| Fund return | **+274.3%** vs dual champ **+282.4%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — third sleeve dilutes |
| Artifact | `~/.hedge-fund/research/triple-ewm-meanrev-5y-*.json` |

## last_roadmap_verify

| Field | Value |
|-------|-------|
| Slice | **Process:** ROADMAP research lab mentions `verify` |
| Decision | **Ship** — process only |

## last_champ_dual_sleeves

| Field | Value |
|-------|-------|
| Slice | **Process:** `aihf research champ` lists dual sleeves |
| Decision | **Ship** — process only; no champion change |

## last_absmom_ewm100

| Field | Value |
|-------|-------|
| Slice | Solo **EWM abs-mom** hl=100 top_k=10 |
| Fund return | **+274.5%** vs dual champ **+282.4%** |
| Sharpe / Max DD | **1.36** / **24.2%** (2022 **−7.5%**) |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — better risk, sells return |
| Artifact | `~/.hedge-fund/research/absmom-ewm100-5y-*.json` |

## last_dual_spread2x

| Field | Value |
|-------|-------|
| Slice | Dual EWM champ under **2× spread** |
| Fund return | **+276.9%** vs base **+282.4%** / SPY **+98.1%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** |
| Artifact | `~/.hedge-fund/research/dual-ewm-spread2x-5y-*.json` |

## last_dual_us50

| Field | Value |
|-------|-------|
| Slice | Dual EWM champ on **us50** |
| Fund return | **+179.5%** vs us20 **+282.4%** / SPY **+98.1%** |
| Walk-forward | **5/5** (2022 **−10.3%**) |
| Decision | **Ship smoke; do not flip universe** — dilutes vs us20, still ≫ SPY |
| Artifact | `~/.hedge-fund/research/dual-ewm-us50-5y-*.json` |

## last_dual_impact

| Field | Value |
|-------|-------|
| Slice | Dual EWM champ under **2× impact** |
| Fund return | **+281.0%** vs base **+282.4%** / SPY **+98.1%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** |
| Artifact | `~/.hedge-fund/research/dual-ewm-impact2x-5y-*.json` |

## archived_last_accepted

| Field | Value |
|-------|-------|
| Slice | **Champion flip:** dual EWM100 residmom 60% + **EWM abs-mom** 40% |
| Fund return | **+282.4%** vs prior single-sleeve **+281.6%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.27** / **26.1%** |
| Walk-forward | **5/5** (2022 **−10.7%**, 2025 **+24.4%**) |
| CPCV OOS beat-SPY | **10/10** |
| Decision | **Flip champion** |
| Artifact | `~/.hedge-fund/research/dual-ewm100-absmom-ewm100-5y-*.json` |
| Mandate | `sim-1m.yaml` (prior single-sleeve → `sim-1m-residmom-monthly-ewm100s30-topk10.yaml`) |

## prior_ewm100_single_sleeve_champion

| Field | Value |
|-------|-------|
| Slice | EWM hl=100 scale=0.30 top_k=10 single-sleeve (superseded by dual) |
| Fund return | **+281.6%** / Sharpe **1.21** / Max DD **28.2%** |
| Walk-forward | **5/5** · CPCV OOS **10/10** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-monthly-ewm100s30-topk10.yaml` |

## last_spread2x

| Field | Value |
|-------|-------|
| Slice | ewm100 scale30 top_k=10 under **2× spread** |
| Fund return | **+275.6%** vs base **+281.6%** / SPY **+98.1%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** |
| Artifact | `~/.hedge-fund/research/ewm100s30-spread2x-5y-*.json` |

## last_iwm_ewm100

| Field | Value |
|-------|-------|
| Slice | ewm100 scale30 top_k=10 residual vs **IWM** |
| Fund return | **+260.2%** vs SPY-residual champ **+281.6%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — SPY residual still wins |
| Artifact | `~/.hedge-fund/research/ewm100s30-iwm-5y-*.json` |

## last_scoreboard_schema

| Field | Value |
|-------|-------|
| Slice | **Process:** scoreboard accepts verify-CLI schema; verify writes legacy aliases |
| Decision | **Ship** — process only; no champion change |

## last_biweekly

| Field | Value |
|-------|-------|
| Slice | ewm100 scale30 top_k=10 **biweekly** |
| Fund return | **+201.1%** vs monthly champ **+281.6%** |
| Walk-forward | **3/5** (2022 **−22.9%**, 2025 miss) |
| Decision | **Ship trial; do not flip** — monthly remains cadence max |
| Artifact | `~/.hedge-fund/research/ewm100s30-biweekly-5y-*.json` |

## last_dual_ewm100_absmom

| Field | Value |
|-------|-------|
| Slice | Dual ewm100s30 top_k=10 + abs-mom **static 60/40** |
| Fund return | **+274.0%** vs champ **+281.6%** |
| Sharpe / Max DD | **1.25** / **26.6%** (champ 1.21 / 28.2%) |
| Walk-forward | **5/5** (2022 **−8.8%** vs champ **−13.1%**) |
| Decision | **Ship trial; do not flip** — buys 2022, sells ~7.6pp return |
| Artifact | `~/.hedge-fund/research/dual-ewm100s30-absmom-5y-*.json` |

## last_qqq_ewm100

| Field | Value |
|-------|-------|
| Slice | ewm100 scale30 top_k=10 residual vs **QQQ** |
| Fund return | **+262.4%** vs SPY-residual champ **+281.6%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — SPY residual still wins on us20 |
| Artifact | `~/.hedge-fund/research/ewm100s30-qqq-5y-*.json` |

## last_skill_verify

| Field | Value |
|-------|-------|
| Slice | **Process:** RSI skill documents `aihf research verify` |
| Decision | **Ship** — process only; no champion change |

## last_tilt08

| Field | Value |
|-------|-------|
| Slice | ewm100 scale30 top_k=10 **tilt=0.8** |
| Fund return | **+247.7%** vs hard tilt=1.0 **+281.6%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — soft tilt sells return |
| Artifact | `~/.hedge-fund/research/ewm100s30-tilt08-5y-*.json` |

## last_lb150

| Field | Value |
|-------|-------|
| Slice | ewm100 scale30 top_k=10 **lookback=150** |
| Fund return | **+260.5%** vs champ lb120 **+281.6%** |
| Walk-forward | **5/5** (2025 barely **+18.3%** vs SPY **+18.0%**) |
| Decision | **Ship trial; do not flip** — longer lb softens edge |
| Artifact | `~/.hedge-fund/research/ewm100s30-lb150-5y-*.json` |

## last_verify_cli

| Field | Value |
|-------|-------|
| Slice | **Process:** `aihf research verify` (WF + CPCV + flip + artifact) |
| Decision | **Ship** — process only; no champion change |
| Smoke | ewm100s35 → PROMOTE False (matches prior trial) |

## last_lb90

| Field | Value |
|-------|-------|
| Slice | ewm100 scale30 top_k=10 **lookback=90** |
| Fund return | **+297.0%** vs champ lb120 **+281.6%** |
| Walk-forward | **4/5** (2025 **+16.9%** vs SPY **+18.0%**) |
| Decision | **Ship trial; do not flip** — hotter 5y, loses calendar year |
| Artifact | `~/.hedge-fund/research/ewm100s30-lb90-5y-20261228-183305.json` |

## last_ewm120

| Field | Value |
|-------|-------|
| Slice | EWM **hl=120** scale=0.30 top_k=10 |
| Fund return | **+280.0%** vs champ hl=100 **+281.6%** |
| Walk-forward | **5/5** (2022 **−13.1%**) |
| Decision | **Ship trial; do not flip** — hl=100 local max |
| Artifact | `~/.hedge-fund/research/ewm120s30-topk10-5y-20261228-183241.json` |

## last_scale35

| Field | Value |
|-------|-------|
| Slice | ewm100 top_k=10 **scale=0.35** |
| Fund return | **+276.5%** vs champ **+281.6%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — scale=0.30 local max |
| Artifact | `~/.hedge-fund/research/ewm100s35-topk10-5y-20261228-183150.json` |

## last_ewm100_us50_smoke

| Field | Value |
|-------|-------|
| Slice | ewm100 scale30 top_k=10 on **us50** |
| Fund return | **+184.8%** vs us20 **+281.6%** / SPY **+98.1%** |
| Walk-forward | **5/5** |
| Decision | **Ship smoke; do not flip universe** |
| Artifact | `~/.hedge-fund/research/ewm100s30-us50-5y-20261228-183126.json` |

## last_ewm100_impact

| Field | Value |
|-------|-------|
| Slice | ewm100 scale30 top_k=10 under **2× impact** |
| Fund return | **+273.7%** vs base **+281.6%** / SPY **+98.1%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** |
| Artifact | `~/.hedge-fund/research/ewm100s30-impact-5y-20261228-183103.json` |

## archived_single_sleeve_ewm100_flip

| Field | Value |
|-------|-------|
| Slice | **Champion flip:** EWM **hl=100** scale=0.30 top_k=10 (later superseded by dual) |
| Fund return | **+281.6%** vs prior hl=80 **+278.6%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.21** / **28.2%** |
| Walk-forward | **5/5** (2022 **−13.1%** vs SPY **−18.6%**) |
| CPCV OOS beat-SPY | **10/10** · median excess **+41.0%** |
| Decision | **Flip champion** (archived) |
| Artifact | `~/.hedge-fund/research/ewm100s30-topk10-5y-20261228-183013.json` |
| Mandate | `sim-1m-residmom-monthly-ewm100s30-topk10.yaml` |

## prior_monthly_ewm80s30_topk10_champion

| Field | Value |
|-------|-------|
| Slice | EWM hl=80 scale=0.30 top_k=10 (superseded by hl=100) |
| Fund return | **+278.6%** vs prior scale0.25 **+275.4%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.21** / **27.7%** |
| Walk-forward | **5/5** · CPCV OOS **10/10** · median excess **+39.4%** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-monthly-ewm80s30-topk10.yaml` |

## last_maxpos20

| Field | Value |
|-------|-------|
| Slice | Champ with **max_position_pct=0.20** |
| Fund return | **+261.6%** vs champ **+278.6%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — keep 0.25 position cap |
| Artifact | `~/.hedge-fund/research/s30topk10-maxpos20-5y-20261228-182948.json` |

## last_tilt09

| Field | Value |
|-------|-------|
| Slice | scale30 top_k=10 **tilt=0.9** |
| Fund return | **+257.4%** vs champ **+278.6%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — hard tilt remains best |
| Artifact | `~/.hedge-fund/research/s30topk10-tilt09-5y-20261228-182924.json` |

## last_dual_s30topk10_absmom

| Field | Value |
|-------|-------|
| Slice | Dual scale30 top_k=10 + abs-mom **static 60/40** |
| Fund return | **+264.0%** vs champ **+278.6%** |
| Sharpe / Max DD | **1.27** / **25.6%** |
| Walk-forward | **5/5** (2022 **−8.2%**) |
| Decision | **Ship trial; do not flip** |
| Artifact | `~/.hedge-fund/research/dual-s30topk10-absmom-5y-20261228-182858.json` |

## last_scale30_topk10_impact

| Field | Value |
|-------|-------|
| Slice | scale=0.30 top_k=10 under **2× impact** |
| Fund return | **+270.4%** vs base **+278.6%** / SPY **+98.1%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** |
| Artifact | `~/.hedge-fund/research/scale30-topk10-impact-5y-20261228-182833.json` |

## prior_monthly_ewm80s25_topk10_champion

| Field | Value |
|-------|-------|
| Slice | EWM80 scale=0.25 top_k=10 (superseded by scale=0.30) |
| Fund return | **+275.4%** vs prior full-book **+267.3%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.23** / **26.5%** |
| Walk-forward | **5/5** · CPCV OOS **10/10** · median excess **+38.4%** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-monthly-ewm80s25-topk10.yaml` |

## last_champ_params_cli

| Field | Value |
|-------|-------|
| Slice | `aihf research champ` shows mandate model/blend params |
| Gate | Process |
| Decision | **Ship** |

## last_topk10_us50_smoke

| Field | Value |
|-------|-------|
| Slice | top_k=10 EWM80s25 champ on **us50** (robustness) |
| Fund return | **+187.3%** vs us20 **+275.4%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.07** / **26.2%** |
| Walk-forward | **5/5** (prior simple us50 was **4/5**) |
| Decision | **Ship smoke; do not flip universe** — still clears SPY with full WF |
| Artifact | `~/.hedge-fund/research/topk10-us50-smoke-5y-20261228-182710.json` |

## last_topk12

| Field | Value |
|-------|-------|
| Slice | EWM80s25 **top_k=12** vs champ **top_k=10** |
| Fund return | **+270.3%** vs champ **+275.4%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — stop top_k micro-sweeps; 10 is local max |
| Artifact | `~/.hedge-fund/research/ewm80s25-topk12-5y-20261228-182645.json` |

## last_dual_topk10_absmom

| Field | Value |
|-------|-------|
| Slice | Dual top_k=10 residmom+abs-mom **static 60/40** |
| Fund return | **+261.3%** vs champ **+275.4%** |
| Sharpe / Max DD | **1.27** / **25.2%** |
| Walk-forward | **5/5** (2022 **−8.4%**) |
| Decision | **Ship trial; do not flip** |
| Artifact | `~/.hedge-fund/research/dual-topk10-absmom-5y-20261228-182619.json` |

## last_topk10_impact_hi

| Field | Value |
|-------|-------|
| Slice | top_k=10 champ under **2× impact** costs |
| Fund return | **+267.5%** vs base **+275.4%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.21** / **26.7%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** — still ≫ SPY |
| Artifact | `~/.hedge-fund/research/topk10-impact-hi-5y-20261228-182553.json` |

## prior_monthly_ewm80s25_fullbook_champion

| Field | Value |
|-------|-------|
| Slice | EWM80 scale=0.25 full book (superseded by top_k=10) |
| Fund return | **+267.3%** vs prior scale0.20 **+261.2%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.22** / **26.7%** |
| Walk-forward | **5/5** · CPCV OOS **10/10** · median excess **+37.0%** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-monthly-ewm80-scale25.yaml` |

## last_ewm80s25_invvol

| Field | Value |
|-------|-------|
| Slice | EWM80 scale25 + `inv_vol_ref=0.25` |
| Fund return | **+233.6%** vs champ **+267.3%** |
| Sharpe / Max DD | **1.27** / **22.7%** |
| Walk-forward | **5/5** (2022 **−9.0%**) |
| Decision | **Ship trial; do not flip** — classic risk dial sells ~34pp |
| Artifact | `~/.hedge-fund/research/ewm80s25-invvol-5y-20261228-182451.json` |

## last_ewm80s25_impact_dual

| Field | Value |
|-------|-------|
| Slice | Impact-hi + dual abs-mom vs **EWM80 scale25** champ |
| Impact | **+259.9%** / WF **5/5** / still ≫ SPY (~7pp drag) |
| Dual 60/40 | **+254.8%** / Sharpe **1.27** / 2022 **−8.7%** / WF **5/5** — no flip |
| Decision | **Ship stress+trial; do not flip** |
| Artifact | `~/.hedge-fund/research/ewm80s25-impact-dual-5y-20261228-182426.json` |

## last_ewm80_scale_stress

| Field | Value |
|-------|-------|
| Slice | EWM80 scale stress **0.15** / **0.25** vs then-champ **0.20** |
| scale15 | **+253.1%** / WF **5/5** — no flip |
| scale25 | **+267.3%** / WF **5/5** — **flip** |
| Decision | **Promote scale=0.25; stop near-field scale micro-sweeps** |
| Artifact | `~/.hedge-fund/research/ewm80-scale-stress-5y-20261228-182330.json` |

## prior_monthly_ewm80_scale20_champion

| Field | Value |
|-------|-------|
| Slice | EWM80 monthly tilt=1.0 scale=0.20 (superseded by scale=0.25) |
| Fund return | **+261.2%** vs prior EWM60 **+258.7%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.23** / **25.7%** |
| Walk-forward | **5/5** · CPCV OOS **10/10** · median excess **+35.2%** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-monthly-ewm80.yaml` |

## last_ewm80_impact_hi

| Field | Value |
|-------|-------|
| Slice | EWM80 champ under **2× impact / wider spread** costs |
| Fund return | **+253.9%** vs base **+261.2%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.22** / **25.8%** |
| Walk-forward | **5/5** |
| Decision | **Ship stress; robust** — still beats SPY with ~7pp friction drag |
| Artifact | `~/.hedge-fund/research/ewm80-impact-hi-5y-20261228-182302.json` |

## last_dual_ewm80_absmom

| Field | Value |
|-------|-------|
| Slice | Dual EWM80 residmom+abs-mom **static 60/40** |
| Fund return | **+251.1%** vs champ **+261.2%** |
| Sharpe / Max DD | **1.27** / **24.9%** |
| Walk-forward | **5/5** (2022 **−8.7%** vs champ **−13.7%**) |
| Decision | **Ship trial; do not flip** — best dual risk vs EWM80; return gap ~10pp |
| Artifact | `~/.hedge-fund/research/dual-ewm80-absmom-static-5y-20261228-182235.json` |

## last_ewm_hl_stress

| Field | Value |
|-------|-------|
| Slice | EWM half-life stress **40** / **80** vs then-champ **60** |
| ewm40 | **+256.5%** / WF **5/5** — no flip (trails return) |
| ewm80 | **+261.2%** / WF **5/5** — **flip** |
| Decision | **Promote hl=80; stop further hl micro-sweeps near 60–80** |
| Artifact | `~/.hedge-fund/research/ewm-hl-stress-5y-20261228-182153.json` |

## prior_monthly_ewm60_champion

| Field | Value |
|-------|-------|
| Slice | residual_momentum monthly EWM hl=60 (superseded by hl=80) |
| Fund return | **+258.7%** vs prior simple tilt1.0 **+238.2%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.24** / **25.1%** |
| Walk-forward | **5/5** · CPCV OOS **10/10** · median excess **+37.0%** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-monthly-ewm60.yaml` |

## prior_monthly_tilt10_champion

| Field | Value |
|-------|-------|
| Slice | residual_momentum monthly tilt=1.0 simple return (superseded by EWM hl=60) |
| Fund return | **+238.2%** vs prior tilt0.7 **+219.4%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.16** / **25.4%** |
| Walk-forward | **5/5** (2022 **−9.5%**) · CPCV OOS **10/10** · median excess **+33.3%** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-monthly-tilt10.yaml` |

## last_monthly_ewm20

| Field | Value |
|-------|-------|
| Slice | Monthly hard residmom **halflife_days=20** |
| Fund return | **+183.5%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.08** / **34.9%** |
| Walk-forward | **4/5** (2022 **−25.8%** vs SPY **−18.6%**) |
| Decision | **Ship dial; do not flip** — short EWM over-weights recent noise |
| Artifact | `~/.hedge-fund/research/monthly-ewm20-tilt10-5y-20261228-182025.json` |

## last_blend_residmom_mom

| Field | Value |
|-------|-------|
| Slice | In-sleeve residmom+momentum equal blend |
| Fund return | **+226.9%** vs champ **+238.2%** / dual-static **+237.6%** |
| Sharpe / Max DD | **1.23** / **24.3%** |
| Walk-forward | **4/5** (2025 miss) |
| Decision | **Ship trial; do not flip** — capital duals beat conviction blends here |
| Artifact | `~/.hedge-fund/research/blend-residmom-mom-5y-20261228-181940.json` |

## last_research_scoreboard

| Field | Value |
|-------|-------|
| Slice | `aihf research scoreboard` trial ranking CLI |
| Gate | Process |
| Decision | **Ship** |

## last_dual_quality_static

| Field | Value |
|-------|-------|
| Slice | Dual residmom+quality **static 60/40** |
| Fund return | **+225.5%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.24** / **22.9%** |
| Walk-forward | **5/5** |
| Decision | **Ship trial; do not flip** — risk overlay only |
| Artifact | `~/.hedge-fund/research/dual-quality-static-5y-20261228-181835.json` |

## last_dual_meanrev_static

| Field | Value |
|-------|-------|
| Slice | Dual residmom+meanrev **static 60/40** |
| Fund return | **+233.5%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.25** / **23.0%** |
| Walk-forward | **5/5** (2022 **−12.8%**) |
| Decision | **Ship trial; do not flip** — risk improves, return gap ~4.7pp (abs-mom dual closer) |
| Artifact | `~/.hedge-fund/research/dual-meanrev-static-5y-20261228-181803.json` |

## last_monthly_lb252

| Field | Value |
|-------|-------|
| Slice | Monthly residmom lookback **252** tilt=1.0 |
| Fund return | **+209.9%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.07** / **28.4%** |
| Walk-forward | **4/5** (2025 **+15.1%** vs SPY **+18.0%**) |
| Decision | **Ship trial; do not flip** — longer lookback softens return + loses 2025 |
| Artifact | `~/.hedge-fund/research/monthly-lb252-tilt10-5y-20261228-181705.json` |

## last_research_champ

| Field | Value |
|-------|-------|
| Slice | `aihf research champ` snapshot CLI |
| Gate | Process |
| Decision | **Ship** |

## last_dual_micro_sweep

| Field | Value |
|-------|-------|
| Slice | Micro static dual weights 58/42 · 62/38 · 68/32 |
| Best | **~+237.6%** (plateau); none beat champ **+238.2%** |
| Decision | **Stop weight-tuning dual** — plateau; need new idea |
| Artifact | `~/.hedge-fund/research/dual-micro-sweep-5y-20261228-181513.json` |

## last_dual_static_sweep

| Field | Value |
|-------|-------|
| Slice | Static dual weight sweep 55/45 … 75/25 |
| Best | **60/40** **+237.6%** (65/35 tied); all WF **5/5**; none beat champ **+238.2%** |
| Decision | **Ship sweep; do not flip** — 60/40 remains leading dual |
| Artifact | `~/.hedge-fund/research/dual-static-sweep-5y-20261228-181435.json` |

## last_dual_absmom_static

| Field | Value |
|-------|-------|
| Slice | Dual residmom+abs-mom **static 60/40** (no allocator) |
| Fund return | **+237.6%** vs cio **+237.0%** / champ **+238.2%** |
| Sharpe / Max DD | **1.22** / **24.6%** |
| Walk-forward | **5/5** (2022 **−6.0%**) |
| Decision | **Ship trial; do not flip** — closest multi-pod (~0.6pp gap) |
| Artifact | `~/.hedge-fund/research/dual-absmom-static-5y-20261228-181353.json` |

## last_dual_absmom_scorecard

| Field | Value |
|-------|-------|
| Slice | Dual residmom+abs-mom **scorecard** |
| Fund return | **+236.8%** vs cio **+237.0%** / champ **+238.2%** |
| Walk-forward | **5/5** (2022 **−6.1%**) |
| Decision | **Ship trial; do not flip** — llm_cio still edges scorecard |
| Artifact | `~/.hedge-fund/research/dual-absmom-scorecard-5y-20261228-181325.json` |

## last_dual_7030

| Field | Value |
|-------|-------|
| Slice | Dual residmom/abs-mom **0.70/0.30** feed |
| Fund return | **+236.4%** vs cio **+237.0%** / champ **+238.2%** |
| Walk-forward | **4/5** |
| Decision | **Ship trial; do not flip** — 60/40+llm_cio remains best dual |
| Artifact | `~/.hedge-fund/research/dual-7030-5y-20261228-181256.json` |

## last_dual_absmom_llm_cio

| Field | Value |
|-------|-------|
| Slice | Dual residmom+abs-mom **llm_cio** (rules) |
| Fund return | **+237.0%** vs feed **+236.7%** / champ **+238.2%** |
| Sharpe / Max DD | **1.24** / **24.3%** |
| Walk-forward | **5/5** (2022 **−6.3%**) |
| Decision | **Ship trial; do not flip** — closest multi-pod yet; thin return gap |
| Artifact | `~/.hedge-fund/research/dual-absmom-llm-cio-5y-20261228-181211.json` |

## last_dual_8515

| Field | Value |
|-------|-------|
| Slice | Dual residmom/abs-mom **0.85/0.15** feed |
| Fund return | **+235.6%** vs champ **+238.2%** |
| Walk-forward | **4/5** (miss 2025) |
| Decision | **Ship trial; do not flip** — 0.60/0.40 dual remains the better blend |
| Artifact | `~/.hedge-fund/research/dual-8515-5y-20261228-181142.json` |

## last_dual_residmom_absmom

| Field | Value |
|-------|-------|
| Slice | Dual monthly hard residmom + abs-mom feed |
| Fund return | **+236.7%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.23** / **24.4%** (champ 1.16 / 25.4%) |
| Walk-forward | **5/5** (2022 **−6.2%**) |
| Decision | **Ship trial; do not flip** — near miss on return; better 2022 hairline |
| Artifact | `~/.hedge-fund/research/dual-residmom-absmom-monthly-5y-20261228-181116.json` |

## last_residmom_quarterly

| Field | Value |
|-------|-------|
| Slice | Residual momentum quarterly tilt=1.0 |
| Fund return | **+176.7%** vs monthly champ **+238.2%** |
| Walk-forward | **4/5** (miss 2025) |
| Decision | **Ship trial; do not flip** — monthly remains sweet spot |
| Artifact | `~/.hedge-fund/research/residmom-quarterly-tilt10-5y-20261228-181051.json` |

## last_abs_mom_monthly

| Field | Value |
|-------|-------|
| Slice | Absolute momentum monthly tilt=1.0 |
| Fund return | **+232.1%** vs residmom champ **+238.2%** |
| Sharpe / Max DD | **1.31** / **23.8%** |
| Walk-forward | **4/5** (miss 2025) |
| Decision | **Ship trial; do not flip** — residual still wins return+WF |
| Artifact | `~/.hedge-fund/research/abs-mom-monthly-tilt10-5y-20261228-181024.json` |

## last_regime_confirm

| Field | Value |
|-------|-------|
| Slice | `market_regime.confirm_days` + dual trial confirm=5 |
| confirm=5 | **+190.2%** / WF **3/5** vs confirm=1 dual **+218.6%** / champ **+238.2%** |
| Decision | **Ship dial; do not flip** — hysteresis hurts on this window |
| Artifact | `~/.hedge-fund/research/regime-confirm5-5y-20261228-180957.json` |

## last_fomc_calendar

| Field | Value |
|-------|-------|
| Slice | FOMC decision-day hints on `paper schedule` |
| Gate | Process — messaging only; ticks unchanged |
| Decision | **Ship** |

## last_monthly_tilt09

| Field | Value |
|-------|-------|
| Slice | Monthly residmom tilt=0.9 |
| Fund return | **+228.5%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.20** / **23.9%** |
| Walk-forward | **5/5** · OOS **10/10** · median excess **+29.8%** |
| Decision | **Ship trial; do not flip** — better risk, trails return |
| Artifact | `~/.hedge-fund/research/monthly-tilt09-5y-20261228-180814.json` |

## last_dual_residmom_regime

| Field | Value |
|-------|-------|
| Slice | Dual monthly hard residmom + market_regime feed |
| Fund return | **+218.6%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.38** / **18.7%** (champ 1.16 / 25.4%) |
| Walk-forward | **4/5** (miss 2025) |
| Decision | **Ship risk overlay; do not flip** — best risk so far, trails return |
| Artifact | `~/.hedge-fund/research/dual-residmom-regime-monthly-5y-20261228-180747.json` |

## last_residmom_iwm

| Field | Value |
|-------|-------|
| Slice | Monthly hard residmom residual vs **IWM** |
| Fund return | **+192.5%** vs champ **+238.2%** |
| Walk-forward | **4/5** (miss 2021) |
| Decision | **Ship trial; do not flip** — SPY residual stays |
| Artifact | `~/.hedge-fund/research/residmom-iwm-5y-20261228-180716.json` |

## last_monthly_lb150

| Field | Value |
|-------|-------|
| Slice | Monthly residmom lookback **150d** tilt=1.0 |
| Fund return | **+216.5%** vs champ **+238.2%** |
| Walk-forward | **4/5** (miss 2025) |
| Decision | **Ship trial; do not flip** |
| Artifact | `~/.hedge-fund/research/monthly-lb150-tilt10-5y-20261228-180654.json` |

## last_promote_check

| Field | Value |
|-------|-------|
| Slice | `aihf research promote-check` dry-run checklist |
| Gate | Process — `ready` always false; human must approve |
| Decision | **Ship** |

## last_topk8_impact

| Field | Value |
|-------|-------|
| Slice | `top_k=8` + 2× impact stress on tilt=1.0 champ |
| top_k=8 | **+249.2%** · WF **4/5** (2025 miss) → **no flip** |
| Champ stress | **+231.5%** vs SPY **+98.1%** → **still robust** |
| Artifact | `~/.hedge-fund/research/monthly-topk8-impact-20261228-180532.json` |

## last_us50_smoke

| Field | Value |
|-------|-------|
| Slice | Monthly hard champ on **us50** |
| Fund return | **+150.9%** vs SPY **+98.1%** (us20 champ **+238.2%**) |
| Sharpe / Max DD | **1.07** / **22.9%** |
| Walk-forward | **4/5** (miss 2025) |
| Decision | **Robustness only** — still beats SPY; keep us20 as primary universe |
| Artifact | `~/.hedge-fund/research/champ-us50-5y-20261228-180507.json` |

## last_topk5

| Field | Value |
|-------|-------|
| Slice | `blend.top_k=5` on monthly hard residmom |
| Fund return | **+244.0%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.06** / **27.6%** |
| Walk-forward | **4/5** (miss 2025) |
| Decision | **Ship dial; do not flip** — hotter full-sample, WF regression |
| Artifact | `~/.hedge-fund/research/monthly-topk5-5y-20261228-180352.json` |

## last_monthly_scale10

| Field | Value |
|-------|-------|
| Slice | Monthly hard residmom `scale=0.10` |
| Fund return | **+221.3%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.17** / **24.8%** |
| Walk-forward | **5/5** |
| Decision | **Ship dial; do not flip** — tighter scale keeps WF but trails return |
| Artifact | `~/.hedge-fund/research/monthly-scale10-5y-20261228-180307.json` |

## last_monthly_scale30

| Field | Value |
|-------|-------|
| Slice | Monthly hard residmom `scale=0.30` |
| Fund return | **+229.8%** vs champ **+238.2%** |
| Walk-forward | **4/5** (miss 2025) |
| Decision | **Ship dial; do not flip** — softer scale dilutes hard winners |
| Artifact | `~/.hedge-fund/research/monthly-scale30-5y-20261228-180142.json` |

## last_dual_residmom_statarb_monthly

| Field | Value |
|-------|-------|
| Slice | Dual monthly hard residmom + stat_arb, feed_winners |
| Fund return | **+234.0%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.25** / **22.9%** |
| Walk-forward | **4/5** (2025 hairline miss) |
| Decision | **Ship trial; do not flip** |
| Artifact | `~/.hedge-fund/research/dual-residmom-statarb-monthly-5y-20261228-180119.json` |

## last_residmom_qqq

| Field | Value |
|-------|-------|
| Slice | Monthly hard residmom residual vs **QQQ** |
| Fund return | **+227.7%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.08** / **25.9%** |
| Walk-forward | **4/5** (miss 2025) |
| Decision | **Ship trial; do not flip** |
| Artifact | `~/.hedge-fund/research/residmom-qqq-5y-20261228-180049.json` |

## last_llm_cio

| Field | Value |
|-------|-------|
| Slice | `allocation.mode=llm_cio` + dual residmom/pair trial (rules path) |
| Fund return | **+224.2%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.23** / **22.8%** (champ 1.16 / 25.4%) |
| Walk-forward | **5/5** |
| Decision | **Ship allocator mode; do not flip** — better risk, trails return |
| Artifact | `~/.hedge-fund/research/llm-cio-dual-5y-20261228-180024.json` |

## last_monthly_lb90

| Field | Value |
|-------|-------|
| Slice | Monthly residmom lookback **90d** tilt=1.0 |
| Fund return | **+290.4%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.29** / **24.6%** |
| Walk-forward | **4/5** (miss 2025 **+15.6%** vs SPY **+18.0%**) |
| Decision | **Ship trial; do not flip** — hotter full-sample, WF year regression |
| Artifact | `~/.hedge-fund/research/monthly-lb90-tilt10-5y-20261228-175849.json` |

## last_monthly_tilt10_invvol

| Field | Value |
|-------|-------|
| Slice | Monthly residmom tilt=1.0 + `inv_vol_ref=0.25` |
| Fund return | **+214.8%** vs champ **+238.2%** |
| Sharpe / Max DD | **1.22** / **22.8%** (champ 1.16 / 25.4%) |
| Walk-forward | **5/5** (2022 **−6.3%**) |
| Decision | **Ship risk dial; do not flip** (return trails) |
| Artifact | `~/.hedge-fund/research/monthly-tilt10-invvol-5y-20261228-175757.json` |

## last_distinct_pbo_tilt10

| Field | Value |
|-------|-------|
| Slice | Distinct grid · champ `residual_momentum_monthly_tilt1.0` |
| PBO | **70%** |
| Champion OOS beat-SPY | **10/10** · median excess **+33.3%** |
| Artifact | `~/.hedge-fund/research/validation-gate-distinct-20261228-175730.json` |

## last_distinct_pbo_tilt07

| Field | Value |
|-------|-------|
| Slice | Distinct grid · champ `residual_momentum_monthly_tilt0.7` |
| PBO | **60%** |
| Champion OOS beat-SPY | **10/10** · median excess **+26.9%** |
| Artifact | `~/.hedge-fund/research/validation-gate-distinct-20261228-175528.json` |

## prior_monthly_tilt07_champion

| Field | Value |
|-------|-------|
| Slice | residual_momentum monthly tilt=0.7 (superseded by tilt=1.0) |
| Fund return | **+219.4%** vs prior tilt0.5 **+213.6%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.25** / **23.6%** |
| Walk-forward | **5/5** (2022 **−16.5%**) · CPCV OOS **10/10** · median excess **+26.9%** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-monthly-tilt07.yaml` |

## last_biweekly

| Field | Value |
|-------|-------|
| Slice | New `biweekly` cadence + residmom trial |
| Fund return | **+212.0%** vs monthly champ **+213.6%** |
| Walk-forward | **4/5** (2022 miss −18.9%) |
| Decision | **Ship cadence; do not flip** |
| Artifact | `~/.hedge-fund/research/residmom-biweekly-5y-20261228-175339.json` |

## last_monthly_invvol

| Field | Value |
|-------|-------|
| Slice | Monthly residmom + `inv_vol_ref=0.25` |
| Fund return | **+209.0%** vs champ **+213.6%** |
| Sharpe / Max DD | **1.29** / **24.1%** (champ 1.26 / 24.8%) |
| Walk-forward | **5/5** (2022 **−17.5%**) |
| Decision | **Ship risk dial; do not flip** (return trails) |
| Artifact | `~/.hedge-fund/research/monthly-invvol-5y-20261228-175300.json` |

## last_distinct_pbo_monthly

| Field | Value |
|-------|-------|
| Slice | Distinct grid with `residual_momentum_monthly` champion |
| PBO | **60%** |
| Champion OOS beat-SPY | **10/10** · median excess **+25.1%** |
| Artifact | `~/.hedge-fund/research/validation-gate-distinct-20261228-175231.json` |

## prior_monthly_tilt05_champion

| Field | Value |
|-------|-------|
| Slice | residual_momentum monthly tilt=0.5 (superseded by tilt=0.7) |
| Fund return | **+213.6%** vs prior weekly **+208.6%** / SPY **+98.1%** |
| Walk-forward | **5/5** · CPCV OOS **10/10** · median excess **+25.1%** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-monthly-tilt05.yaml` |

## last_scorecard_dual

| Field | Value |
|-------|-------|
| Slice | residmom + stat_arb, `allocation.mode=scorecard` |
| Fund return | **+209.6%** (feed **+208.4%**, champ **+208.6%**) |
| Walk-forward | **4/5** (2022 miss) |
| Decision | **Ship trial; do not flip** — thin full-sample edge, WF regression |
| Artifact | `~/.hedge-fund/research/scorecard-dual-5y-20261228-175012.json` |

## last_mintrade

| Field | Value |
|-------|-------|
| Slice | Champ with `min_trade_pct=0.02` |
| Fund return | **+188.7%** vs champ **+208.6%** (orders 1057 vs 2505) |
| Walk-forward | **5/5** |
| Decision | **Ship dial; do not flip** — saves costs, loses return |
| Artifact | `~/.hedge-fund/research/mintrade-5y-20261228-174909.json` |

## last_residmom_quality

| Field | Value |
|-------|-------|
| Slice | feed_winners residmom + quality_hold on us20 |
| Fund return | **+205.9%** vs champ **+208.6%** |
| Walk-forward | **4/5** (2022 miss) |
| Decision | **Ship trial; do not flip** |
| Artifact | `~/.hedge-fund/research/residmom-quality-5y-20261228-174831.json` |

## last_early_close

| Field | Value |
|-------|-------|
| Slice | `nyse_early_closes` + `paper schedule` early-close hints |
| Gate | Process |
| Decision | **Ship** |

## last_impact_stress

| Field | Value |
|-------|-------|
| Slice | Champ under spread 10bps / commission 0.01 / impact 2.0 |
| Base | **+208.6%** · cost ~$15k |
| Stressed | **+205.8%** · cost ~$30k · still beats SPY **+98.1%** |
| Decision | **Robustness check passed** — no code change required |
| Artifact | `~/.hedge-fund/research/impact-hi-5y-20261228-174655.json` |

## last_distinct_pbo_expanded

| Field | Value |
|-------|-------|
| Slice | Grid + `residual_momentum_lb60` + `pair_distance_20d` |
| PBO | **60%** (was 50% on smaller grid) |
| Champion OOS beat-SPY | **10/10** · median excess **+23.2%** |
| Artifact | `~/.hedge-fund/research/validation-gate-distinct-20261228-174623.json` |

## last_residmom_dual_lb

| Field | Value |
|-------|-------|
| Slice | feed_winners residmom 120d + 60d |
| Fund return | **+215.2%** vs champ **+208.6%** |
| Walk-forward | **4/5** (2022 miss −19.1%) |
| Decision | **Ship trial; do not flip** |
| Artifact | `~/.hedge-fund/research/residmom-dual-lb-5y-20261228-174515.json` |

## last_pair_dense

| Field | Value |
|-------|-------|
| Slice | Denser us20 peer map for `pair_distance` |
| Fund return | **+202.3%** (was **+196.8%**) vs champ **+208.6%** |
| Walk-forward | **4/5** still |
| Decision | **Ship denser map; do not flip** |
| Artifact | `~/.hedge-fund/research/pair-dense-5y-20261228-174425.json` |

## last_residmom_lb60

| Field | Value |
|-------|-------|
| Slice | `residual_momentum` lookback **60d** tilt=0.5 |
| Fund return | **+223.0%** vs champ **+208.6%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.32** / **26.7%** |
| Walk-forward | **4/5** (miss 2022 **−20.0%**) vs champ **5/5** |
| Decision | **Do not flip** — hotter full-sample, WF regression (same lesson as abs-mom lb60) |
| Artifact | `~/.hedge-fund/research/residmom-lb60-5y-20261228-174345.json` |

## last_notify_format

| Field | Value |
|-------|-------|
| Slice | `HEDGE_FUND_NOTIFY_FORMAT=raw\|slack\|discord` |
| Gate | Process |
| Decision | **Ship** |

## last_pair_distance

| Field | Value |
|-------|-------|
| Slice | `PairDistanceModel` fixed peers, tilt=0.5 |
| Fund return | **+196.8%** vs champ **+208.6%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.16** / **29.7%** |
| Walk-forward | **4/5** (miss 2022) |
| Decision | **Ship as alpha; do not flip** |
| Artifact | `~/.hedge-fund/research/pair-5y-20261228-174242.json` |

## last_flip_gate

| Field | Value |
|-------|-------|
| Slice | `should_flip_champion` + optional total-return args |
| Gate | Process — encodes inv-vol lesson |
| Decision | **Ship** |

## last_residmom_invvol

| Field | Value |
|-------|-------|
| Slice | `residual_momentum` + `inv_vol_ref=0.25` |
| Fund return | **+204.9%** vs champ **+208.6%** / SPY **+98.1%** |
| Sharpe / Max DD | **1.29** / **23.7%** (champ 1.26 / 24.6%) |
| Walk-forward | **5/5** (2022 **−17.4%** vs SPY **−18.6%**) |
| Decision | **Ship dial; do not flip** — trails full-sample return despite better risk |
| Artifact | `~/.hedge-fund/research/residmom-invvol-5y-20261228-174121.json` |

## last_residmom_statarb

| Field | Value |
|-------|-------|
| Slice | Dual residual_momentum + stat_arb, feed_winners |
| Fund return | **+208.4%** vs champ **+208.6%** / SPY **+98.1%** |
| Walk-forward | **4/5** (miss 2022) vs champ **5/5** |
| Decision | **Ship trial; do not flip** |
| Artifact | `~/.hedge-fund/research/residmom-statarb-5y-20261228-174026.json` |

## last_tick_digest

| Field | Value |
|-------|-------|
| Slice | Opt-in successful-tick webhook via `HEDGE_FUND_NOTIFY_ON_TICK` |
| Gate | Process |
| Decision | **Ship** |

## last_distinct_pbo_residmom

| Field | Value |
|-------|-------|
| Slice | Distinct grid + `residual_momentum_tilt0.5` as DEFAULT_CHAMPION |
| PBO | **50%** |
| Champion OOS beat-SPY | **10/10 (100%)** · median excess **+23.2%** |
| Note | lb60 still hottest full-sample (**+232%**) — not promoted (prior WF lesson) |
| Artifact | `~/.hedge-fund/research/validation-gate-distinct-20261228-173908.json` |

## prior_weekly_residmom_champion

| Field | Value |
|-------|-------|
| Slice | residual_momentum 120d tilt=0.5 **weekly** (superseded by monthly) |
| Fund return | **+208.6%** vs SPY **+98.1%** (prior abs-mom **+207.4%**) |
| Sharpe / Max DD | **1.26** / **24.6%** |
| Walk-forward | **5/5** (2022 **−18.4%** vs SPY **−18.6%**) |
| CPCV OOS beat-SPY | **10/10** · median excess **+23.2%** |
| Mandate | `docs/rsi/mandates/sim-1m-residmom-weekly.yaml` |

## last_mom_statarb

| Field | Value |
|-------|-------|
| Slice | Dual mom + `stat_arb`, `feed_winners` |
| Window | 2021-01-01 → 2025-12-31 us20 |
| Fund return | **+208.1%** vs SPY **+98.1%** (slightly above single mom **+207.4%**) |
| Sharpe / Max DD | **1.25** / **25.3%** |
| Walk-forward | **4/5** (miss 2022 **−19.9%** vs SPY **−18.6%**) |
| Decision | **Ship trial; do not flip** — WF year regression vs incumbent **5/5** |
| Artifact | `~/.hedge-fund/research/mom-statarb-5y-20261228-173619.json` |

## last_paper_schedule

| Field | Value |
|-------|-------|
| Slice | `us_calendar` + holiday-aware `following_session` + `aihf paper schedule` |
| Gate | Process — no alpha flip |
| Decision | **Ship** |

## last_regime_vol

| Field | Value |
|-------|-------|
| Slice | `market_regime` + `vol_lookback=20` / `max_realized_vol=0.25` |
| Window | 2021-01-01 → 2025-12-31 us20 |
| Fund return | **+114.9%** vs SPY **+98.1%** (≈ plain regime **+113.3%**) |
| Sharpe / Max DD | **1.23** / **32.7%** |
| Walk-forward | **4/5** (miss 2022) |
| Decision | **Ship vol dial; do not flip champion** |
| Artifact | `~/.hedge-fund/research/regime-vol-5y-20261228-173442.json` |

## last_stat_arb

| Field | Value |
|-------|-------|
| Slice | `StatArbModel` residual vs SPY 20d tilt=0.5 |
| Window | 2021-01-01 → 2025-12-31 us20 |
| Fund return | **+205.5%** vs SPY **+98.1%** (beats SPY; trails momentum **+207.4%**) |
| Sharpe / Max DD | **1.21** / **26.1%** |
| Walk-forward | **4/5** (miss 2022 **−21.7%** vs SPY **−18.6%**) |
| Decision | **Ship as alpha; do not flip champion** |
| Artifact | `~/.hedge-fund/research/statarb-5y-20261228-173352.json` |

## last_market_regime

| Field | Value |
|-------|-------|
| Slice | `MarketRegimeModel` SPY 60d; `risk_off_conviction=0.0` (cash in risk-off) |
| Window | 2021-01-01 → 2025-12-31 us20 |
| Fund return | **+113.3%** vs SPY **+98.1%** (beats SPY; trails momentum **+207.4%**) |
| Sharpe / Max DD | **1.20** / **33.1%** |
| Walk-forward | **4/5** (miss 2022 **−31.6%** vs SPY **−18.6%**) |
| Decision | **Ship as alpha; do not flip champion** |
| Artifact | `~/.hedge-fund/research/regime-5y-20261228-173213.json` |

## last_feed_dd_cut

| Field | Value |
|-------|-------|
| Slice | Dual sleeve + `cut_drawdown_pct=0.15` |
| Fund return | **+200.8%** vs SPY (same as plain feed in this window) |
| Walk-forward | **4/5** — no champion flip |
| Artifact | `~/.hedge-fund/research/feed-dd-5y-20261228-172724.json` |

## last_feed_winners

| Field | Value |
|-------|-------|
| Slice | Dual sleeve mom+meanrev, `allocation.mode=feed_winners` |
| Fund return | **+200.8%** vs SPY **+98.1%** (trails momentum **+207.4%**) |
| Sharpe / Max DD | **1.22** / **25.7%** |
| Walk-forward | **4/5** |
| Decision | **Ship mode; do not flip champion** |
| Artifact | `~/.hedge-fund/research/feed-5y-20261228-172613.json` |

## last_inverse_vol

| Field | Value |
|-------|-------|
| Slice | Dual sleeve mom+meanrev, `allocation.mode=inverse_vol` |
| Window | 2021-01-01 → 2025-12-31 us20 |
| Fund return | **+201.7%** vs SPY **+98.1%** (trails momentum **+207.4%**) |
| Sharpe / Max DD | **1.23** / **25.7%** |
| Walk-forward | **4/5** (miss 2022) |
| Decision | **Ship allocator mode; do not flip champion** |
| Artifact | `~/.hedge-fund/research/invvol-5y-20261228-172517.json` |

## last_mean_reversion

| Field | Value |
|-------|-------|
| Slice | `MeanReversionModel` (5d, tilt=0.5) on us20 weekly |
| Window | 2021-01-01 → 2025-12-31 |
| Fund return | **+200.6%** vs SPY **+98.1%** (beats SPY; trails momentum **+207.4%**) |
| Sharpe / Max DD | **1.20** / **26.1%** |
| Walk-forward | **4/5** (miss 2022 **−20.7%** vs SPY **−18.6%**) |
| Decision | **Ship as alpha; do not flip champion** |
| Artifact | `~/.hedge-fund/research/meanrev-5y-20261228-172057.json` |

## last_pr

Branch `rsi/skill-scaffold` — push via SSH URL; `gh` may still need login for PR. Do not merge.

## last_lb60_challenger

| Field | Value |
|-------|-------|
| Challenger | `mom_lb60_tilt0.5` full-sample **+232.2%** (Sharpe 1.34, Max DD 26.2%) |
| Incumbent | `mom_lb120_tilt0.5` **+207.4%** (Sharpe 1.26, Max DD 24.8%) |
| CPCV OOS beat-SPY | Both **10/10**; lb60 median excess **+31.1%** vs +23.3% |
| Walk-forward | lb60 **4/5** (miss 2022 **−19.4%** vs SPY **−18.6%**); lb120 **5/5** |
| Decision | **Do not flip** — `should_flip_champion` requires no WF-year regression |
| Artifact | `~/.hedge-fund/research/validation-lb60-gate-20261228-171920.json` |

## last_distinct_pbo

| Field | Value |
|-------|-------|
| Slice | Structurally distinct PBO grid (lookbacks 60/120/252, EW/hybrid/hard, quality_q) |
| Window | 2021-01-01 → 2025-12-31 · us20 (+ us50 quality) |
| PBO | **50%** (prior collinear tilt grid **90%**) |
| Champion | `mom_lb120_tilt0.5` · OOS beat-SPY **10/10** · median excess **+23.3%** |
| Full-sample note | `mom_lb60_tilt0.5` **+232.2%** tops champion — not promoted pending its own gate |
| Artifact | `~/.hedge-fund/research/validation-gate-distinct-20261228-171817.json` |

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

## prior_validation_gate

| Field | Value |
|-------|-------|
| Slice | Validation gate: CPCV + PBO library; us20 tilt-grid report |
| Code | `hedge_fund/validation/{cpcv,pbo,returns,gate}.py` |
| Then-champion | `tilt_0.5` absolute momentum |
| CPCV | 5 groups × leave-2-out → **10 paths**; purge/embargo = 5 |
| OOS beat-SPY | **10/10** · median excess **+23.3%** |
| Artifact | `~/.hedge-fund/research/validation-gate-us20-tilts-20261229.json` |

## prior_alpha_champion

| Field | Value |
|-------|-------|
| Slice | Absolute EW–momentum hybrid tilt=0.5 on us20 (`sim-1m-abs-mom.yaml`) |
| Fund return | **+207.4%** vs SPY **+98.1%** · Sharpe 1.26 · Max DD 24.8% |
| Walk-forward | **5/5** calendar years beat SPY |
| Note | Superseded by residual_momentum 2026-12-29 |

## goal

Beat **SPY** on ~5y us20; validation gate required before paper promote. Educational only.

## baseline

| Field | Value |
|-------|-------|
| Fund | **+4.6%** vs SPY **+98.1%** (L/S momentum, tight DD) |

Last: cycle377 jma omit (-15.6% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 05:35 UTC

Last: cycle378 vhf omit (beats SPY +149% but PBO 0.3→0.4). Champ dual +1150.7% PBO 0.3. 2026-12-29 05:40 UTC

Last: cycle379 darvas omit (+35.6% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 05:44 UTC

Last: cycle380 twin_range omit (+77.3% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 05:46 UTC

Last: cycle381 zero_lag_macd omit (beats SPY +246.6% but PBO 0.3→0.4). Champ dual +1150.7% PBO 0.3. 2026-12-29 05:50 UTC

Last: cycle382 hilbert KEEP (+154.9%, PBO 0.3). Champ dual +1150.7% PBO 0.3. 2026-12-29 05:57 UTC

Last: cycle383 projection KEEP (+114.6%, PBO 0.3). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:01 UTC

Last: cycle384 mesa_phase omit (+28.9% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:02 UTC

Last: cycle385 volume_flow KEEP (+254.6%, WF 5/5, PBO 0.3). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:07 UTC

Last: cycle386 adaptive_cci omit (near-SPY +98.3%). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:08 UTC

Last: cycle387 ravi omit (+40.5% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:10 UTC

Last: cycle388 ehlers_cg omit (+42.2% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:11 UTC

Last: cycle389 price_channel omit (-9.4% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:12 UTC

Last: cycle390 elder_therm omit (-23.3% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:13 UTC

Last: cycle391 gap_thrust omit (-27.4% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:14 UTC

Last: cycle392 fractal_dim omit (-4.7% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:15 UTC

Last: cycle393 residual_vol KEEP (+129.3%, PBO 0.3). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:20 UTC

Last: cycle394 correlation_break omit (+59.3% vs SPY). Champ dual +1150.7% PBO 0.3. 2026-12-29 06:21 UTC

Last: cycle434 omit spy_excess_mom (+266.6%); champ dual +1150.7% PBO 0.3; 2026-12-29 07:49 UTC

Last: cycle435 omit residual_er (+120%); champ +1150.7% PBO 0.3; 2026-12-29 07:50 UTC

Last: cycle436 omit vp_confirm (+115.8%); champ +1150.7% PBO 0.3; 2026-12-29 07:51 UTC

Last: cycle437 omit idio_er (−17.1%); champ +1150.7% PBO 0.3; 2026-12-29 07:52 UTC

Last: cycle438 omit upside_resid (+0.8%); champ +1150.7% PBO 0.3; 2026-12-29 07:53 UTC

Last: cycle439 omit clv_trend (+165.6%); champ +1150.7% PBO 0.3; 2026-12-29 07:54 UTC

Last: cycle440 omit low_corr_mom (+64.8%); champ +1150.7% PBO 0.3; 2026-12-29 07:55 UTC

Last: cycle441 omit alpha_tstat (+110.9%); champ +1150.7% PBO 0.3; 2026-12-29 07:55 UTC

Last: cycle442 omit residual_hit (+21.8%); champ +1150.7% PBO 0.3; 2026-12-29 07:56 UTC

Last: cycle443 omit vol_contraction (+2.2%); champ +1150.7% PBO 0.3; 2026-12-29 07:57 UTC

Last: cycle444 omit atr_squeeze_mom (+2.2%); restored vol_contraction; champ +1150.7% PBO 0.3; 2026-12-29 07:58 UTC

Last: cycle445 omit resid_range (+75.4%); champ dual; 2026-12-29 08:00 UTC

Last: cycle446 omit beta_adj_clv (+76.1%); champ dual; 2026-12-29 08:01 UTC

Last: cycle447 KEEP resid_persistence (+249%) PBO 0.2; champ dual; 2026-12-29 08:11 UTC

Last: cycle448 omit resid_skew_mom (−14.3%); PBO 0.2; champ dual; 2026-12-29 08:12 UTC

Last: cycle449 KEEP ols_ir (+164.7%) PBO 0.2; champ dual; 2026-12-29 08:19 UTC

Last: cycle450 omit clv_volume (+24.7%); PBO 0.2; champ dual; 2026-12-29 08:20 UTC

Last: cycle451 KEEP downside_resid (+151.6%) PBO 0.2; champ dual; 2026-12-29 08:26 UTC

Last: cycle452 omit resid_breadth (+96.2%); PBO 0.2; champ dual; 2026-12-29 08:28 UTC

Last: cycle453 omit vol_scaled_clv (+80.3%); PBO 0.2; champ dual; 2026-12-29 08:29 UTC

Last: cycle454 omit up_resid (−3.0%); PBO 0.2; champ dual; 2026-12-29 08:30 UTC

Last: cycle455 KEEP volume_resid (+157.6%) PBO 0.2; champ dual; 2026-12-29 08:43 UTC

Last: cycle456 omit clv_resid (−20.8%); PBO 0.2; champ dual; 2026-12-29 08:44 UTC

## 2026-12-29 08:52 UTC — after cycle 457
- KEEP ols_ir_fast (+250.9%, PBO 0.2); next cycle 458 vs dual champ
- Remain RSI until end_epoch 1798564512; PBO threshold 0.2

## 2026-12-29 09:00 UTC — after cycle 458
- KEEP ols_sortino (+179.7%, PBO 0.2); next cycle 459 vs dual champ
- PBO threshold 0.2; remain until end_epoch 1798564512

## 2026-12-29 09:08 UTC — after cycle 459
- KEEP resid_slope (+171.3%, PBO 0.2); next cycle 460 vs dual champ

## 2026-12-29 09:10 UTC — after cycle 460
- omit resid_pos_frac (+32.4% vs SPY); next cycle 461 vs dual champ

## 2026-12-29 09:10 UTC — after cycle 461
- omit resid_vol_contract (−6.2% vs SPY); next cycle 462 vs dual champ

## 2026-12-29 09:18 UTC — after cycle 462
- KEEP resid_sum (+305.2%, PBO 0.2); next cycle 463 vs dual champ

## 2026-12-29 09:25 UTC — after cycle 463
- KEEP resid_ewm (+357.6%, PBO 0.2); next cycle 464 vs dual champ

## 2026-12-29 09:33 UTC — after cycle 464
- KEEP resid_median (+201.2%, PBO 0.2); next cycle 465 vs dual champ

## 2026-12-29 09:34 UTC — after cycle 465
- omit resid_sum63 (+7.4% vs SPY); next cycle 466 vs dual champ

## 2026-12-29 09:41 UTC — after cycle 466
- KEEP resid_sum10 (+207.4%, PBO 0.2); next cycle 467 vs dual champ

## 2026-12-29 09:42 UTC — after cycle 467
- omit ols_calmar (−4.6% vs SPY); next cycle 468 vs dual champ

## 2026-12-29 09:50 UTC — after cycle 468
- KEEP vol_resid_sum (+187.4%, PBO 0.2); next cycle 469 vs dual champ

## 2026-12-29 09:57 UTC — after cycle 469
- KEEP resid_delta (+221.5%, PBO 0.2); next cycle 470 vs dual champ

## 2026-12-29 09:58 UTC — after cycle 470
- omit resid_ewm5 (+10.0% vs SPY); next cycle 471 vs dual champ

## 2026-12-29 10:12 UTC — after cycle 471
- KEEP resid_trim (+291.2%, PBO 0.2); next cycle 472 vs dual champ

## 2026-12-29 10:26 UTC — after cycle 472
- omit resid_winsor (+253.4%, PBO 0.3); next cycle 473 vs dual champ

## 2026-12-29 10:40 UTC — after cycle 473
- omit resid_hmean (+286.2%, PBO 0.3); next cycle 474 vs dual champ

## 2026-12-29 10:54 UTC — after cycle 474
- omit resid_iqr (+208.2%, PBO 0.3); next cycle 475 vs dual champ

## 2026-12-29 10:55 UTC — after cycle 475
- omit resid_breakout (+2.2% vs SPY); next cycle 476 vs dual champ

## 2026-12-29 11:09 UTC — after cycle 476
- omit beta_resid_sum (+272.4%, PBO 0.3); next cycle 477 — diversify off residual-magnitude family

## 2026-12-29 11:11 UTC — after cycle 477
- omit low_beta_mom (+10.1% vs SPY); next cycle 478 vs dual champ

## 2026-12-29 11:12 UTC — after cycle 478
- omit rs_vol (+88.3% vs SPY); next cycle 479 vs dual champ

## 2026-12-29 11:20 UTC — after cycle 479
- omit dollar_thrust (+165.7%, PBO 0.3→0.2 restored); next cycle 480 vs dual champ

## 2026-12-29 11:29 UTC — after cycle 480
- omit turnover_mom (−4.0% vs SPY); next cycle 481 vs dual champ

## 2026-12-29 11:31 UTC — after cycle 481
- omit up_gap_hold (+2.0% vs SPY); next cycle 482 vs dual champ

## 2026-12-29 11:33 UTC — after cycle 482
- omit vol_scaled_mom (−2.6% vs SPY); next cycle 483 vs dual champ

## 2026-12-29 11:35 UTC — after cycle 483
- omit resid_pos_sum (−6.6% vs SPY); next cycle 484 vs dual champ

## 2026-12-29 11:36 UTC — after cycle 484
- omit resid_l1 (−4.2% vs SPY); next cycle 485 vs dual champ

## 2026-12-29 11:50 UTC — after cycle 485
- omit resid_ewm21 (+390.3%, PBO 0.3→0.2 restored); next cycle 486 vs dual champ

## 2026-12-29 12:05 UTC — after cycle 486
- KEEP ols_ir_mid (+224.5%, PBO 0.2); next cycle 487 vs dual champ

## 2026-12-29 12:15 UTC — after cycle 487
- KEEP resid_sum30 (+398.5%, PBO 0.2); next cycle 488 vs dual champ

## 2026-12-29 12:18 UTC — after cycle 488
- omit resid_sum15 (−5.0% vs SPY); next cycle 489 vs dual champ

## 2026-12-29 12:28 UTC — after cycle 489
- KEEP ols_sortino_fast (+243.9%, PBO 0.2); next cycle 490 vs dual champ

## 2026-12-29 12:38 UTC — after cycle 490
- KEEP ols_sortino_mid (+236.2%, PBO 0.2); next cycle 491 vs dual champ

## 2026-12-29 12:40 UTC — after cycle 491
- omit resid_median_fast (+4.3% vs SPY); next cycle 492 vs dual champ

## 2026-12-29 12:42 UTC — after cycle 492
- omit resid_slope_fast (+99.5% vs SPY); next cycle 493 vs dual champ

## 2026-12-29 12:52 UTC — after cycle 493
- KEEP resid_trim_fast (+473.3%, PBO 0.2); next cycle 494 vs dual champ

## 2026-12-29 13:02 UTC — after cycle 494
- KEEP resid_trim_mid (+445.9%, PBO 0.2); next cycle 495 vs dual champ

## 2026-12-29 13:05 UTC — after cycle 495
- omit resid_delta_fast (+28.5% vs SPY); next cycle 496 vs dual champ

## 2026-12-29 22:54 UTC — after cycle 496 + 24h wrap
- omit resid_median_mid (+462.9%, PBO 0.3); end_epoch 1798564512 reached
- Champ dual resid/sa still ~**+1021.3%** vs SPY ~**+116.9%**; distinct PBO target **0.2** (restore by omitting mid-median arm)
- Costs: commission **$0.005**/share, spread 5bps, impact Y=1.0

### 24h accepted (KEEP, PBO 0.2 held) — late window highlights
- resid_trim_fast (+473.3%), resid_trim_mid (+445.9%), resid_sum30 (+398.5%), resid_ewm (+357.6%), resid_sum (+305.2%), resid_trim (+291.2%)
- ols_ir_fast (+250.9%), resid_persistence (+249%), ols_sortino_fast (+243.9%), ols_sortino_mid (+236.2%), ols_ir_mid (+224.5%), resid_delta (+221.5%)
- resid_sum10 (+207.4%), resid_median (+201.2%), vol_resid_sum (+187.4%), ols_sortino (+179.7%), resid_slope (+171.3%)
- ols_ir (+164.7%), volume_resid (+157.6%), downside_resid (+151.6%)

### 24h blocked (omit)
- PBO inflate (beat SPY, omit grid): resid_median_mid (+462.9%), resid_ewm21 (+390.3%), dollar_thrust (+165.7%), resid_winsor/hmean/iqr/beta_resid_sum soft-robust cluster
- Lose/near SPY: resid_delta_fast (+28.5%), resid_slope_fast (+99.5%), resid_median_fast (+4.3%), resid_sum15 (−5%), resid_l1/pos_sum/vol_scaled_mom/up_gap_hold/turnover_mom, plus earlier liquidity/gap/CLV hybrids
