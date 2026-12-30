# RSI Changelog

## 2026-12-30 07:36 UTC — SPX50 dual + q05 rolling verify (no us20 flip)

- OpenD up on 127.0.0.1:11111. `spx50.yaml` priced all **50** names; no trim. us20 ⊆ spx50 still holds.
- **Dual @ SPX50:** +939.0% vs SPY +116.2%; Sharpe 1.37; Max DD 32.1%; WF **6/6**; OOS **100%**; self-compare PROMOTE True — **do not flip** us20 champ.
- **q05 @ SPX50:** +865.6% vs champ +939.0% / SPY +116.2%; WF **6/6**; OOS **100%**; PROMOTE False — quality dilutes dual.
- Lesson: dual resid+sa still crushes SPY on a wider liquid SPX pool, but trails us20 rolling (~+1021%). Keep us20 primary.

## 2026-12-30 06:51 UTC — NDX100 quality-triple verify (no us20 flip)

- Trimmed `ndx100.yaml` for OpenD gaps: SNDK/ALAB/FER/ARM/CEG/GEHC/NBIS/APP → **88** names.
- **q05 @ NDX100:** +31.4% vs champ +31.7% / SPY +116.2%; WF 4/6; OOS 30%; PROMOTE False.
- **q10 @ NDX100:** +40.0% vs champ +31.7%; WF 5/6; OOS 30%; PROMOTE True *on NDX only* — still ≪ SPY; **do not flip** us20 champ.
- **q05 @ us20:** +938.2% vs champ +1020.9%; WF 5/6 (2026 miss); PROMOTE False — quality dilutes dual.
- Lesson: dual resid+sa edge is us20-specific; static NDX100 destroys full-sample vs SPY. Keep quality triple as research trial.

## 2026-12-30 04:44 UTC — NDX100 quality-triple verify blocked (OpenD down)

- Task 3 rolling verify for q05/q10 on `ndx100.yaml` plus q05 us20 control was **not run**.
- Evidence: `nc -z 127.0.0.1 11111` → Connection refused; no TCP listener on 11111. Rechecked after dispatch; still down.
- No fund/SPY/WF/OOS/promote numbers recorded. `sim-1m.yaml` not flipped. `ndx100.yaml` not trimmed.
- Unblock: start OpenD on 11111 and re-run the three `aihf research verify` commands (`HEDGE_FUND_QUALITY_LLM=off`, `HEDGE_FUND_DATA_PROVIDER=futu`).

## 2026-12-29 22:54 UTC — cycle 496 omit resid_median_mid (+462.9%, PBO 0.3)

- Mid residual median (30d) beats SPY hard (WF 5/6 OOS 100%) but raises distinct PBO 0.2→0.3; omit grid arm. Prefer resid_median (42d) / resid_trim_mid keepers.
- 24h RSI window ended (end_epoch 1798564512); wrap summary in state.md.

## 2026-12-29 13:05 UTC — cycle 495 omit resid_delta_fast (+28.5% vs SPY +116.9%)

- Fast residual-sum delta (5d) loses SPY; prefer resid_delta (10d) keeper.

## 2026-12-29 13:02 UTC — cycle 494 KEEP resid_trim_mid PBO 0.2 (+445.9% vs SPY +116.9%)

- Mid trimmed residual mean (30d); WF 6/6 OOS 100%; distinct PBO **0.2** (held).
- Keeper — leave in default grid; freeze off dual.

## 2026-12-29 12:52 UTC — cycle 493 KEEP resid_trim_fast PBO 0.2 (+473.3% vs SPY +116.9%)

- Fast trimmed residual mean (21d); WF 5/6 OOS 100%; distinct PBO **0.2** (held).
- Keeper — leave in default grid; freeze off dual.

## 2026-12-29 12:42 UTC — cycle 492 omit resid_slope_fast (+99.5% vs SPY +116.9%)

- Fast residual slope near-misses SPY; prefer resid_slope (42d) keeper.

## 2026-12-29 12:40 UTC — cycle 491 omit resid_median_fast (+4.3% vs SPY +116.9%)

- Fast residual median collapses; prefer resid_median (42d) keeper.

## 2026-12-29 12:38 UTC — cycle 490 KEEP ols_sortino_mid PBO 0.2 (+236.2% vs SPY +116.9%)

- Mid residual Sortino (42d); WF 4/6 OOS 90%; distinct PBO **0.2** (held).
- Keeper — leave in default grid; freeze off dual.

## 2026-12-29 12:28 UTC — cycle 489 KEEP ols_sortino_fast PBO 0.2 (+243.9% vs SPY +116.9%)

- Fast residual Sortino (21d); WF 5/6 OOS 90%; distinct PBO **0.2** (held).
- Keeper — leave in default grid; freeze off dual.

## 2026-12-29 12:18 UTC — cycle 488 omit resid_sum15 (−5.0% vs SPY +116.9%)

- 15d residual sum collapses; sweet spot is sum10/sum21/sum30 (not 15 or 63).

## 2026-12-29 12:15 UTC — cycle 487 KEEP resid_sum30 PBO 0.2 (+398.5% vs SPY +116.9%)

- Mid residual sum (30d); WF 5/6 OOS 100%; distinct PBO **0.2** (held).
- Keeper — leave in default grid; freeze off dual.

## 2026-12-29 12:05 UTC — cycle 486 KEEP ols_ir_mid PBO 0.2 (+224.5% vs SPY +116.9%)

- Mid-horizon beta residual IR (42d); WF 3/6 OOS 90%; distinct PBO **0.2** (held).
- Keeper — leave in default grid; freeze off dual.

## 2026-12-29 11:50 UTC — cycle 485 omit resid_ewm21 (+390.3%, PBO 0.3→0.2)

- Slow residual EWM hl=21 beats SPY (WF 6/6 OOS 100%) but raises distinct PBO 0.2→0.3; arm removed; PBO restored **0.2**.

## 2026-12-29 11:36 UTC — cycle 484 omit resid_l1 (−4.2% vs SPY +116.9%)

- Signed residual L1 collapses; prefer signed sum/ewm/trim keepers over L1 magnitude.

## 2026-12-29 11:35 UTC — cycle 483 omit resid_pos_sum (−6.6% vs SPY +116.9%)

- Positive-only residual sum collapses; signed resid_sum keeper remains the useful pole.

## 2026-12-29 11:33 UTC — cycle 482 omit vol_scaled_mom (−2.6% vs SPY +116.9%)

- Raw return IR loses SPY; prefer residual IR keepers (ols_ir / residual_sharpe).

## 2026-12-29 11:31 UTC — cycle 481 omit up_gap_hold (+2.0% vs SPY +116.9%)

- Up-gap hold-through mean year-beats often but path collapses; omit from default grid.

## 2026-12-29 11:29 UTC — cycle 480 omit turnover_mom (−4.0% vs SPY +116.9%)

- High-turnover-day return sum collapses vs SPY; WF 4/6 but path fails; omit from default grid.

## 2026-12-29 11:20 UTC — cycle 479 omit dollar_thrust (+165.7%, PBO 0.3→0.2)

- Dollar-volume thrust beats SPY (+165.7% vs +116.9%) but raises distinct PBO 0.2→0.3; arm removed; PBO restored **0.2**.

## 2026-12-29 08:44 UTC — cycle456 clv_resid OMIT (−20.8% vs SPY +116.9%)

- CLV × residual hybrid loses SPY hard; WF 0/6. Prefer separate closing_strength / ols_ir keepers.

## 2026-12-29 08:43 UTC — cycle455 volume_resid KEEP PBO 0.2 (+157.6% vs SPY +116.9%)

- Beta residual × rel-vol confirm; WF 4/6 OOS 50%; distinct PBO **0.2** (held).
- Keeper — leave in default grid; freeze off dual.

## 2026-12-29 08:30 UTC — cycle454 up_resid OMIT (−3.0% vs SPY +116.9%)

- Up-day beta residual mean year-beats sometimes but total collapses; prefer downside_resid.

## 2026-12-29 08:29 UTC — cycle453 vol_scaled_clv OMIT (+80.3% vs SPY +116.9%)

- CLV/ATR% loses SPY; WF 1/6. Prefer closing_strength level keeper.

## 2026-12-29 08:28 UTC — cycle452 resid_breadth OMIT (+96.2% vs SPY +116.9%)

- Beta-resid hit-rate loses SPY (like residual_hit); prefer magnitude/IR/persistence keepers.

## 2026-12-29 08:26 UTC — cycle451 downside_resid KEEP PBO 0.2 (+151.6% vs SPY +116.9%)

- Down-market beta residual mean; WF 4/6 OOS 60%; distinct PBO **0.2** (held).
- Keeper — leave in default grid; freeze off dual.

## 2026-12-29 08:20 UTC — cycle450 clv_volume OMIT (+24.7% vs SPY +116.9%)

- CLV×relvol product loses SPY; WF 2/6. Prefer closing_strength / volume_thrust keepers.

## 2026-12-29 08:19 UTC — cycle449 ols_ir KEEP PBO 0.2 (+164.7% vs SPY +116.9%)

- Beta-only CAPM residual IR; WF 4/6 OOS 80%; distinct PBO **0.2** (held).
- Fixed intercept-residual bug (mean≈0); keeper — leave in default grid; freeze off dual.

## 2026-12-29 08:12 UTC — cycle448 resid_skew_mom OMIT (−14.3% vs SPY +116.9%)

- Residual skew + mean gate loses SPY (raw residual_skew also lost); WF 3/6.

## 2026-12-29 08:11 UTC — cycle447 resid_persistence KEEP PBO 0.2 (+249.0% vs SPY +116.9%)

- Residual ACF(1) gated on +mean; WF 6/6 OOS 100%; distinct gate PBO **0.2** (was 0.3).
- Strong keeper — leave in default grid; freeze off dual.

## 2026-12-29 08:01 UTC — cycle446 beta_adj_clv OMIT (+76.1% vs SPY +116.9%)

- Low-beta × CLV loses SPY; WF 2/6. Prefer closing_strength / treynor keepers.

## 2026-12-29 08:00 UTC — cycle445 resid_range OMIT (+75.4% vs SPY +116.9%)

- Idio share of |moves| loses SPY; WF 2/6. Champ still dual (+1021.3% this window).

## 2026-12-29 07:58 UTC — cycle443/444 fix: restore vol_contraction; atr_squeeze_mom OMIT (+2.2%)

- Accidental overwrite of existing vol_contraction; restored prior ATR-compression API.
- Retried idea as atr_squeeze_mom (short/long ATR% × mom): +2.2% vs SPY +98.1%, WF 0/5.

## 2026-12-29 07:57 UTC — cycle443 vol_contraction OMIT (+2.2% vs SPY +98.1%)

- Short/long ATR% contraction × mom loses SPY; WF 0/5.

## 2026-12-29 07:56 UTC — cycle442 residual_hit OMIT (+21.8% vs SPY +98.1%)

- Residual hit-rate loses SPY; WF 1/5; consistency metric alone insufficient.

## 2026-12-29 07:55 UTC — cycle441 alpha_tstat OMIT (+110.9% vs SPY +98.1%, trails champ)

- OLS alpha t-stat soft-beats SPY; WF 3/5; freeze off dual (jensen raw alpha already omit).

## 2026-12-29 07:55 UTC — cycle440 low_corr_mom OMIT (+64.8% vs SPY +98.1%)

- Low-corr gated momentum loses SPY; WF 3/5 OOS 30%.

## 2026-12-29 07:54 UTC — cycle439 clv_trend OMIT (+165.6% vs SPY +98.1%, trails champ)

- CLV slope soft-beats SPY; WF 3/5; freeze off dual (closing_strength already keeper).

## 2026-12-29 07:53 UTC — cycle438 upside_resid OMIT (+0.8% vs SPY +98.1%)

- Upside-day residual mean loses SPY on total; WF 4/5 but path-dependent collapse.

## 2026-12-29 07:52 UTC — cycle437 idio_er OMIT (−17.1% vs SPY +98.1%)

- Stock-ER/SPY-ER ratio gated on positive resid; loses SPY hard; WF 1/5.

## 2026-12-29 07:51 UTC — cycle436 vp_confirm OMIT (+115.8% vs SPY +98.1%, trails champ)

- Rel-vol × CLV confirmation soft-beats SPY; WF 3/5 OOS 50%; freeze off dual.

## 2026-12-29 07:50 UTC — cycle435 residual_er OMIT (+120.0% vs SPY +98.1%, trails champ)

- Residual Kaufman ER soft-beats SPY; WF 3/5; freeze off dual.

## 2026-12-29 07:49 UTC — cycle434 spy_excess_mom OMIT (+266.6% vs SPY +98.1%, loses champ +1150.7%)

- Soft beat SPY but far below dual-resid champion; PBO not gated (solo).
- Distinct from residual_momentum / rs_spy / jensen_alpha / idio_slope (simple excess return).

## cycle433 — body_momentum omit (loses SPY) — 2026-12-29 07:48 UTC
- Challenger fund=+6.9% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 20%.
- Mean signed body fraction underperforms (prefer qstick / closing_strength / body_ratio).

## cycle432 — gap_momentum omit (loses SPY) — 2026-12-29 07:47 UTC
- Challenger fund=-10.7% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 0%.
- Cum overnight gap underperforms (prefer overnight_gap; overnight_drift already omitted).

## cycle431 — volume_thrust keep PBO 0.3 (+115.8%) — 2026-12-29 07:47 UTC
- Challenger fund=+115.8% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 70%.
- Distinct gate with volume_thrust arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle430 — high_low_ratio omit (loses SPY) — 2026-12-29 07:41 UTC
- Challenger fund=+9.8% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 20%.
- close/sma(H,L) score underperforms (prefer close_percentile / donchian).

## cycle429 — residual_corr keep PBO 0.3 (+113.1%) — 2026-12-29 07:40 UTC
- Challenger fund=+113.1% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 70%.
- Distinct gate with residual_corr arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle428 — drawdown_recovery omit (loses SPY) — 2026-12-29 07:33 UTC
- Challenger fund=+85.4% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 40%.
- DD-recovery score underperforms buy-and-hold (prefer downside_capture / calmar omit).

## cycle427 — return_entropy omit (loses SPY) — 2026-12-29 07:32 UTC
- Challenger fund=-16.9% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 1/5; OOS 0%.
- Low sign-entropy underperforms (prefer efficiency_ratio / trend_r2).

## cycle426 — vw_momentum omit (loses SPY) — 2026-12-29 07:32 UTC
- Challenger fund=-0.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 0%.
- Volume-weighted return underperforms (prefer volume_flow / momentum).

## cycle425 — residual_accel keep PBO 0.3 (+122.1%) — 2026-12-29 07:30 UTC
- Challenger fund=+122.1% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 70%.
- Distinct gate with residual_accel arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle424 — intraday_mom omit (loses SPY) — 2026-12-29 07:25 UTC
- Challenger fund=+1.7% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 10%.
- Mean open→close underperforms (prefer qstick / body_ratio / closing_strength).

## cycle423 — overnight_drift omit (loses SPY) — 2026-12-29 07:25 UTC
- Challenger fund=-3.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 0%.
- Mean overnight gap underperforms (prefer overnight_gap / gap_fade).

## cycle422 — idio_slope keep PBO 0.3 (+262.7%) — 2026-12-29 07:24 UTC
- Challenger fund=+262.7% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 4/5; OOS 100%.
- Distinct gate with idio_slope arm: PBO **0.3** (held). Strong keeper — leave in default grid.

## cycle421 — closing_strength keep PBO 0.3 (+118.6%) — 2026-12-29 07:18 UTC
- Challenger fund=+118.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 70%.
- Distinct gate with closing_strength arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle420 — range_expansion omit (loses SPY) — 2026-12-29 07:12 UTC
- Challenger fund=-16.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 0%.
- Range-expansion + upper CLV underperforms (prefer atr_breakout / donchian).

## cycle419 — net_pressure keep PBO 0.3 (+164.8%) — 2026-12-29 07:11 UTC
- Challenger fund=+164.8% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 90%.
- Distinct gate with net_pressure arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle418 — price_volume_corr omit (loses SPY) — 2026-12-29 07:07 UTC
- Challenger fund=-8.0% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 0%.
- Price–volume corr underperforms (prefer volume_flow).

## cycle417 — beta_stability omit (loses SPY) — 2026-12-29 07:06 UTC
- Challenger fund=-3.8% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 4/5; OOS 0%.
- Stable-beta + positive resid underperforms badly full-sample.

## cycle416 — residual_kurtosis omit (PBO 0.3→0.4) — 2026-12-29 07:05 UTC
- Challenger fund=+229.5% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 5/5; OOS 100%.
- Distinct gate with resid-kurt arm: PBO **0.4** (was **0.3**). Omitting from default grid.

## cycle415 — coskew keep PBO 0.3 (+121.9%) — 2026-12-29 07:00 UTC
- Challenger fund=+121.9% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 50%.
- Distinct gate with coskew arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle414 — treynor keep PBO 0.3 (+183.2%) — 2026-12-29 06:56 UTC
- Challenger fund=+183.2% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 5/5; OOS 100%.
- Distinct gate with treynor arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle413 — downside_beta omit (loses SPY) — 2026-12-29 06:51 UTC
- Challenger fund=+71.9% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 50%.
- Low downside-beta + positive resid underperforms (prefer downside_capture).

## cycle412 — er_momentum omit (loses SPY) — 2026-12-29 06:50 UTC
- Challenger fund=+59.5% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 60%.
- ER×momentum underperforms buy-and-hold (prefer residual_momentum / residual_sharpe).

## cycle411 — residual_skew omit (loses SPY) — 2026-12-29 06:49 UTC
- Challenger fund=-2.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 0%.
- Positive resid skew + mean underperforms (raw skew already omitted).

## cycle410 — idio_sortino omit (loses SPY) — 2026-12-29 06:48 UTC
- Challenger fund=+1.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 10%.
- Resid mean/downside-dev underperforms (prefer residual_sharpe).

## cycle409 — jensen_alpha omit (loses SPY) — 2026-12-29 06:47 UTC
- Challenger fund=+8.2% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 20%.
- OLS alpha vs SPY underperforms full-sample (prefer residual_sharpe / residual_momentum).

## cycle408 — volume_breakout omit (loses SPY) — 2026-12-29 06:46 UTC
- Challenger fund=+32.7% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 1/5; OOS 20%.
- Rel-vol surge + upper CLV underperforms (prefer volume_flow).

## cycle407 — vol_ratio omit (loses SPY) — 2026-12-29 06:45 UTC
- Challenger fund=+10.8% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 1/5; OOS 40%.
- Low stock/SPY vol + positive excess underperforms (prefer residual_vol).

## cycle406 — tail_ratio omit (loses SPY) — 2026-12-29 06:44 UTC
- Challenger fund=-0.4% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 1/5; OOS 0%.
- 95th/|5th| tail ratio underperforms badly.

## cycle405 — calmar omit (loses SPY) — 2026-12-29 06:43 UTC
- Challenger fund=+36.9% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 10%.
- Return/maxDD Calmar underperforms buy-and-hold.

## cycle404 — omega omit (loses SPY) — 2026-12-29 06:42 UTC
- Challenger fund=+58.0% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 50%.
- Gains/|losses| Omega underperforms buy-and-hold.

## cycle403 — mom_atr omit (loses SPY) — 2026-12-29 06:41 UTC
- Challenger fund=+1.1% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 10%.
- Momentum/ATR risk-adjusted score underperforms buy-and-hold.

## cycle402 — sortino omit (loses SPY) — 2026-12-29 06:40 UTC
- Challenger fund=-3.4% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 0%.
- Standalone Sortino underperforms badly (prefer residual_sharpe / downside_capture).

## cycle401 — downside_capture keep PBO 0.3 (+121.5%) — 2026-12-29 06:39 UTC
- Solo weekly fund=+121.5% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 70%.
- Distinct gate with downside_capture arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle400 — adv_trend omit (near-SPY) — 2026-12-29 06:34 UTC
- Challenger fund=+91.4% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 50%.
- Rising ADV + momentum near buy-and-hold — omit.

## cycle399 — adaptive_mom omit (loses SPY) — 2026-12-29 06:33 UTC
- Challenger fund=+81.8% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 50%.
- ER-adaptive lookback momentum underperforms buy-and-hold.

## cycle398 — trend_r2 omit (loses SPY) — 2026-12-29 06:31 UTC
- Challenger fund=+40.9% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 4/5; OOS 60%.
- Log-price OLS R² + positive slope underperforms buy-and-hold.

## cycle397 — upside_capture omit (loses SPY) — 2026-12-29 06:31 UTC
- Challenger fund=+3.4% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 4/5; OOS 10%.
- High upside-capture vs SPY collapses in 2022; full-sample underperforms.

## cycle396 — beta_break omit (loses SPY) — 2026-12-29 06:29 UTC
- Challenger fund=+14.2% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 1/5; OOS 20%.
- Low-beta + positive return underperforms buy-and-hold (corr_break already omitted).

## cycle395 — residual_sharpe keep PBO 0.3 (+144.1%) — 2026-12-29 06:30 UTC
- Solo weekly fund=+144.1% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 70%.
- Distinct gate with residual_sharpe arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle394 — correlation_break omit (loses SPY) — 2026-12-29 06:21 UTC
- Challenger fund=+59.3% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 40%.
- Low-corr + positive return underperforms buy-and-hold.

## cycle393 — residual_vol keep PBO 0.3 (+129.3%) — 2026-12-29 06:20 UTC
- Solo weekly fund=+129.3% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 70%.
- Distinct gate with residual_vol arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle392 — fractal_dim omit (loses SPY) — 2026-12-29 06:15 UTC
- Challenger fund=-4.7% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 0%.
- Higuchi FD + SMA filter underperforms (frama already covers fractal family).

## cycle391 — gap_thrust omit (loses SPY) — 2026-12-29 06:14 UTC
- Challenger fund=-27.4% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 1/5; OOS 0%.
- Gap-up + upper-range close too sparse on weekly us20.

## cycle390 — elder_therm omit (loses SPY) — 2026-12-29 06:13 UTC
- Challenger fund=-23.3% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 1/5; OOS 0%.
- Cool-down + up-day filter too sparse / wrong regime.

## cycle389 — price_channel omit (loses SPY) — 2026-12-29 06:12 UTC
- Challenger fund=-9.4% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 0%.
- Channel midpoint distance alone underperforms badly.

## cycle388 — ehlers_cg omit (loses SPY) — 2026-12-29 06:11 UTC
- Challenger fund=+42.2% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 1/5; OOS 0%.
- Rising-CG oscillator underperforms (oversold cog already omitted).

## cycle387 — ravi omit (loses SPY) — 2026-12-29 06:10 UTC
- Challenger fund=+40.5% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 50%.
- RAVI SMA-spread trend strength underperforms buy-and-hold.

## cycle386 — adaptive_cci omit (near-SPY) — 2026-12-29 06:08 UTC
- Challenger fund=+98.3% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 60%.
- ER-adaptive CCI trend sleeve essentially matches buy-and-hold — omit.

## cycle385 — volume_flow keep PBO 0.3 (+254.6%) — 2026-12-29 06:07 UTC
- Solo weekly fund=+254.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF **5/5**; OOS **100%**.
- Distinct gate with volume_flow arm: PBO **0.3** (held). Strong keeper — leave in default grid.

## cycle384 — mesa_phase omit (loses SPY) — 2026-12-29 06:02 UTC
- Challenger fund=+28.9% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 20%.
- MESA phase-rate + SMA filter underperforms; phase delta alone too noisy.

## cycle383 — projection keep PBO 0.3 (+114.6%) — 2026-12-29 06:01 UTC
- Solo weekly fund=+114.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS 50%.
- Distinct gate with projection arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle382 — hilbert keep PBO 0.3 (+154.9%) — 2026-12-29 05:57 UTC
- Solo weekly fund=+154.9% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 3/5; OOS 80%.
- Distinct gate with hilbert arm: PBO **0.3** (held). Keeper — leave in default grid.

## cycle381 — zero_lag_macd omit (PBO 0.3→0.4) — 2026-12-29 05:50 UTC
- Solo weekly fund=+246.6% vs SPY +98.1% (beats SPY); champ +1150.7%; PROMOTE False; WF 4/5; OOS 90%.
- Distinct gate with zl-macd arm: PBO **0.4** (was **0.3**). Omitting from default grid.

## cycle380 — twin_range omit (loses SPY) — 2026-12-29 05:46 UTC
- Challenger fund=+77.3% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 4/5; OOS 60%.
- Twin Range Filter solo weekly trails buy-and-hold despite decent WF.

## cycle379 — darvas omit (loses SPY) — 2026-12-29 05:44 UTC
- Challenger fund=+35.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 1/5; OOS 30%.
- Darvas box breakout solo weekly underperforms buy-and-hold (rare clean boxes).

## cycle378 — vhf omit (PBO 0.3→0.4) — 2026-12-29 05:40 UTC
- Solo weekly fund=+149.0% vs SPY +98.1% (beats SPY); champ +1150.7%; PROMOTE False; WF 3/5; OOS 70%.
- Distinct gate with vhf arm: PBO **0.4** (was **0.3**). Omitting from default grid to preserve hygiene.

## cycle377 — jma omit (loses SPY) — 2026-12-29 05:35 UTC
- Challenger fund=-15.6% vs SPY +98.1%; champ +1150.7%; PROMOTE False; WF 2/5; OOS beat 0%.
- Jurik MA distance approx as solo weekly long_only; underperforms buy-and-hold.

> One line per cycle. Newest first.

| Date | Slice | PR | Outcome |
|------|-------|----|---------|
| 2026-12-29 | choppiness alpha | _pending_ | `done` — solo **+5.5%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | accel_bands alpha | _pending_ | `done` — solo **+97.9%** near-SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | dual_thrust alpha | _pending_ | `done` — solo **+27.4%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | percent_rank alpha | _pending_ | `done` — solo **−10.3%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | waddah alpha + PBO | _pending_ | `done` — solo **+129.7%**; PBO arm **+129.7%**; PBO holds **0.3** |
| 2026-12-29 | vzo alpha | _pending_ | `done` — solo **+69.3%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | highpass alpha | _pending_ | `done` — solo **−21.4%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | ttm_squeeze alpha + PBO | _pending_ | `done` — solo **+127.4%**; PBO arm **+127.4%**; PBO holds **0.3** |
| 2026-12-29 | kalman alpha | _pending_ | `done` — solo **−18.1%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | stiffness alpha + PBO | _pending_ | `done` — solo **+164.4%**; PBO arm **+164.4%**; PBO holds **0.3** |
| 2026-12-29 | itrend alpha | _pending_ | `done` — solo **−7.3%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | sinewave alpha | _pending_ | `done` — solo **+187.1%** but PBO **0.3→0.5**; omit default PBO |
| 2026-12-29 | mama alpha | _pending_ | `done` — solo **−5.6%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | bandpass alpha + PBO | _pending_ | `done` — solo **+115.7%**; PBO arm **+115.7%**; PBO holds **0.3** |
| 2026-12-29 | alma alpha | _pending_ | `done` — solo **−16.9%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | wadl alpha | _pending_ | `done` — solo **−4.8%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | roofing alpha + PBO | _pending_ | `done` — solo **+177.9%**; PBO arm **+177.9%**; PBO holds **0.3** |
| 2026-12-29 | vol_roc alpha | _pending_ | `done` — solo **+86.4%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | skew alpha | _pending_ | `done` — solo **−0.4%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | ulcer alpha | _pending_ | `done` — solo **−9.9%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | rainbow alpha | _pending_ | `done` — solo **+208.1%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | elder_impulse alpha | _pending_ | `done` — solo **−16.8%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | autocorr alpha | _pending_ | `done` — solo **+3.6%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | hurst alpha | _pending_ | `done` — solo **+83.4%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | frama alpha + PBO | _pending_ | `done` — solo **+151.9%**; PBO arm **+151.9%**; PBO holds **0.3** |
| 2026-12-29 | rs_spy alpha | _pending_ | `done` — solo **+5.4%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | t3 alpha | _pending_ | `done` — solo **−13.0%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | decycler alpha | _pending_ | `done` — solo **−7.7%** loses SPY; omit default PBO (holds **0.3**) |
| 2026-12-29 | twiggs_mf alpha + PBO | _pending_ | `done` — solo **+161.4%** WF5/5 OOS100%; PBO holds **0.3** |
| 2026-12-29 | mcginley alpha + PBO | _pending_ | `done` — solo **+171.3%**; PBO arm **+171.3%**; PBO holds **0.3** |
| 2026-12-29 | ad_line alpha + PBO | _pending_ | `done` — solo **+231.2%**; PBO arm keeps grid; PBO **0.4→0.3** |
| 2026-12-29 | chandelier alpha | _pending_ | `done` — solo **−2.7%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | kama alpha | _pending_ | `done` — solo **−4.7%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | fractal alpha + PBO | _pending_ | `done` — solo **+185.9%**; PBO arm **+185.9%**; PBO holds **0.4** |
| 2026-12-29 | bb_pctb alpha | _pending_ | `done` — solo **−6.1%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | ssf alpha | _pending_ | `done` — solo **−16.1%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | dema alpha | _pending_ | `done` — solo **−9.7%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | soft tema3 triple | _pending_ | `blocked` — **+1056%** dilutes dual |
| 2026-12-29 | tema alpha + PBO | _pending_ | `done` — solo **+261.1%**; PBO arm **+261.1%**; PBO holds **0.4** |
| 2026-12-29 | hull alpha | _pending_ | `done` — solo **−9.6%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | gator alpha | _pending_ | `done` — solo **+355.8%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | zlema alpha | _pending_ | `done` — solo **−12.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | vidya alpha | _pending_ | `done` — solo **+98.4%** near-SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | soft alligator3 triple | _pending_ | `blocked` — **+1094%** dilutes dual |
| 2026-12-29 | alligator alpha + PBO | _pending_ | `done` — solo **+135.1%**; PBO arm **+135.1%**; PBO holds **0.4** |
| 2026-12-29 | cyber_cycle alpha | _pending_ | `done` — solo **−16.6%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | cog alpha | _pending_ | `done` — solo **−8.0%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | klinger alpha | _pending_ | `done` — solo **−1.7%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | rwi alpha | _pending_ | `done` — solo **+51.6%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | pivot alpha | _pending_ | `done` — solo **+269.9%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | vol_osc alpha | _pending_ | `done` — solo **+105.0%** near-SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | heikin alpha | _pending_ | `done` — solo **−5.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | soft laguerre3 triple | _pending_ | `blocked` — **+1094%** dilutes dual |
| 2026-12-29 | laguerre alpha + PBO | _pending_ | `done` — solo **+151.1%**; PBO arm **+151.1%**; PBO holds **0.4** |
| 2026-12-29 | asi alpha | _pending_ | `done` — solo **+5.3%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | vpt alpha | _pending_ | `done` — solo **−2.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | connors_rsi alpha | _pending_ | `done` — solo **+123.0%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | smi alpha | _pending_ | `done` — solo **−19.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | wad alpha | _pending_ | `done` — solo **−4.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | pgo alpha | _pending_ | `done` — solo **+100.0%** near-SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | chaikin_vol alpha | _pending_ | `done` — solo **−7.6%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | tsi alpha | _pending_ | `done` — solo **+99.7%** near-SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | soft ii3 triple | _pending_ | `blocked` — **+1114%** dilutes dual |
| 2026-12-29 | intraday_intensity alpha + PBO | _pending_ | `done` — solo **+259.3%**; PBO arm **+259.3%**; PBO holds **0.4** |
| 2026-12-29 | stoch_rsi alpha | _pending_ | `done` — solo **+43.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | vwap_dist alpha | _pending_ | `done` — solo **−18.5%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | soft chande_fo3 triple | _pending_ | `blocked` — **+1093%** dilutes dual |
| 2026-12-29 | chande_fo alpha + PBO | _pending_ | `done` — solo **+109.8%**; PBO arm **+109.8%**; PBO holds **0.4** |
| 2026-12-29 | ichimoku alpha | _pending_ | `done` — solo **+81.5%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | soft demarker3 triple | _pending_ | `blocked` — **+1111%** dilutes dual |
| 2026-12-29 | demarker alpha + PBO | _pending_ | `done` — solo **+155.5%**; PBO arm **+155.5%**; PBO holds **0.4** |
| 2026-12-29 | rvi alpha | _pending_ | `done` — solo **+171.3%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | soft schaff3 triple | _pending_ | `blocked` — **+1086%** dilutes dual |
| 2026-12-29 | schaff alpha + PBO | _pending_ | `done` — solo **+131.1%**; PBO arm **+131.1%**; PBO holds **0.4** |
| 2026-12-29 | pvi alpha | _pending_ | `done` — solo **−4.5%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | soft qstick3 triple | _pending_ | `blocked` — **+1083%** dilutes dual |
| 2026-12-29 | ret_z alpha | _pending_ | `done` — solo **+97.2%** near-SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | hv_rank alpha | _pending_ | `done` — solo **−5.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | psar alpha | _pending_ | `done` — solo **−9.9%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | nvi alpha | _pending_ | `done` — solo **−17.6%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | qstick alpha + PBO | _pending_ | `done` — solo **+154.4%**; PBO arm **+154.4%**; PBO holds **0.4** |
| 2026-12-29 | linreg alpha | _pending_ | `done` — solo **−10.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | awesome alpha | _pending_ | `done` — solo **+74.9%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | emv alpha | _pending_ | `done` — solo **+74.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | bop alpha | _pending_ | `done` — solo **+3.2%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | cmo alpha | _pending_ | `done` — solo **−1.3%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | kst alpha | _pending_ | `done` — solo **−5.1%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | fisher alpha + PBO | _pending_ | `done` — solo **+102.8%**; PBO arm **+102.8%**; PBO holds **0.4** |
| 2026-12-29 | soft coppock3 triple | _pending_ | `blocked` — **+1099%** dilutes dual |
| 2026-12-29 | coppock alpha + PBO | _pending_ | `done` — solo **+139.3%**; PBO arm **+139.3%**; PBO holds **0.4** |
| 2026-12-29 | chaikin_osc alpha | _pending_ | `done` — solo **+46.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | roc alpha | _pending_ | `done` — solo **+167.0%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | soft vortex3 triple | _pending_ | `blocked` — **+1101%** dilutes dual |
| 2026-12-29 | mass_index alpha | _pending_ | `done` — solo **−6.1%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | vortex alpha + PBO | _pending_ | `done` — solo **+150.5%**; PBO arm **+150.5%**; PBO holds **0.4** |
| 2026-12-29 | soft dpo3 triple | _pending_ | `blocked` — **+1082%** dilutes dual |
| 2026-12-29 | dpo alpha + PBO | _pending_ | `done` — solo **+108.3%**; PBO arm **+108.3%**; PBO holds **0.4** |
| 2026-12-29 | elder_ray alpha | _pending_ | `done` — solo **−10.2%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | supertrend alpha | _pending_ | `done` — solo **−13.2%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | ppo alpha | _pending_ | `done` — solo **+10.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | soft trix3 triple | _pending_ | `blocked` — **+1109%** dilutes dual |
| 2026-12-29 | trix alpha + PBO | _pending_ | `done` — solo **+139.6%**; PBO arm **+139.6%**; PBO holds **0.4** |
| 2026-12-29 | soft aroon3 triple | _pending_ | `blocked` — **+1094%** dilutes dual |
| 2026-12-29 | keltner alpha | _pending_ | `done` — solo **−10.1%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | ultimate_osc alpha | _pending_ | `done` — solo **+5.9%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | aroon alpha + PBO | _pending_ | `done` — solo **+108.0%**; PBO arm **+108%**; PBO holds **0.4** |
| 2026-12-29 | macd alpha | _pending_ | `done` — solo **−13.8%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | force_index alpha | _pending_ | `done` — solo **−16.5%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | adx alpha | _pending_ | `done` — solo **+139.2%**; omit default PBO (inflates to **0.7**) |
| 2026-12-29 | williams_r alpha | _pending_ | `done` — solo **+139.9%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | soft mfi3 triple | _pending_ | `blocked` — **+1114%** dilutes dual |
| 2026-12-29 | cci alpha | _pending_ | `done` — solo **+98.4%** near-SPY; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | mfi alpha + PBO | _pending_ | `done` — solo **+172.1%**; PBO arm **+172.1%**; PBO holds **0.4** |
| 2026-12-29 | soft obv3 triple | _pending_ | `blocked` — **+1101%** dilutes dual |
| 2026-12-29 | rsi_osc alpha | _pending_ | `done` — solo **+61.6%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | obv alpha + PBO | _pending_ | `done` — solo **+186.9%**; PBO arm **+186.9%**; PBO holds **0.4** |
| 2026-12-29 | cmf alpha | _pending_ | `done` — solo **+170.4%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | soft stoch3 / suw5 triples | _pending_ | `blocked` — **+1087%** / **+1076%** dilute dual |
| 2026-12-29 | stochastic alpha + PBO | _pending_ | `done` — solo **+136.7%**; PBO arm **+136.7%**; PBO holds **0.4** |
| 2026-12-29 | amihud liquidity alpha | _pending_ | `done` — solo **−14.0%**; omit default PBO (holds **0.4**) |
| 2026-12-29 | soft mid3 / mid5 triples | _pending_ | `blocked` — **+1119%** / **+1099%** dilute dual |
| 2026-12-29 | nr7 narrow-range alpha | _pending_ | `done` — solo **−26.2%**; omit default PBO (holds **0.4**) |
| 2026-12-29 | volume_trend alpha | _pending_ | `done` — solo **+53.9%** loses SPY; omit default PBO (holds **0.4**) |
| 2026-12-29 | prune high_momentum from default PBO | _pending_ | `done` — PBO holds **0.4**; keep mid/typical poles |
| 2026-12-29 | down_streak alpha | _pending_ | `done` — solo **+138.2%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | open_momentum alpha | _pending_ | `done` — solo **+261.2%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | low_momentum alpha | _pending_ | `done` — solo **+245.7%**; omit default PBO (inflates to **0.5**) |
| 2026-12-29 | high_momentum alpha + PBO | _pending_ | `done` — solo **+253.5%**; PBO arm **+253.5%**; PBO holds **0.4** |
| 2026-12-29 | mid_momentum alpha + PBO | _pending_ | `done` — solo **+278.0%**; PBO arm **+278%**; PBO holds **0.4** |
| 2026-12-29 | resid max_avg_upper_wick gate | _pending_ | `done` — capability; uw60 matched; uw50/40/35 trail (**+1068%**/**+952%**/**+927%**) |
| 2026-12-29 | short_upper_wick alpha + PBO | _pending_ | `done` — PBO arm **+106.6%**; PBO holds **0.4** |
| 2026-12-29 | range_momentum alpha + PBO | _pending_ | `done` — PBO arm **+127%**; PBO holds **0.4** |
| 2026-12-29 | typical_momentum alpha + PBO | _pending_ | `done` — solo **+272%**; PBO holds **0.4**; triple dilutes |
| 2026-12-29 | prune relvol from default PBO | _pending_ | `done` — PBO holds **0.4**; hard SPY-loser omitted |
| 2026-12-29 | vol_contraction alpha | _pending_ | `done` — solo **−20.3%**; omit default PBO (inflates to 0.6) |
| 2026-12-29 | lower_wick alpha | _pending_ | `done` — solo **+126.6%**; omit default PBO (inflates to 0.5) |
| 2026-12-29 | soft body3 / min_ER 0.02–0.05 | _pending_ | `blocked` — **+1097%** / **+1102%** / **+998%** trail dual |
| 2026-12-29 | body_ratio alpha | _pending_ | `done` — solo **+270.8%**; omit default PBO (inflates to 0.5) |
| 2026-12-29 | gap_fade alpha + PBO arm | _pending_ | `done` — loses SPY; PBO **0.5→0.4** OOS **100%** |
| 2026-12-29 | close_percentile alpha + PBO | _pending_ | `done` — PBO arm **+113.1%**; PBO holds **0.5** |
| 2026-12-29 | soft ema3 / atrr3 triples | _pending_ | `blocked` — **+1105%** / **+1082%** dilute dual |
| 2026-12-29 | atr_ratio alpha + PBO arm | _pending_ | `done` — near-SPY **+96.8%**; PBO holds **0.5** |
| 2026-12-29 | ema_spread alpha + PBO arm | _pending_ | `done` — PBO arm **+134.4%**; PBO holds **0.5** |
| 2026-12-29 | resid min_avg_clv gate | _pending_ | `blocked` — soft floors trail (**best −0.1 → +984%**) |
| 2026-12-29 | up_streak alpha | _pending_ | `done` — solo **−13.0%**; omit from default PBO |
| 2026-12-29 | sma_distance alpha | _pending_ | `done` — solo **+3.3%**; omit from default PBO (loses SPY) |
| 2026-12-29 | return_accel alpha + PBO arm | _pending_ | `done` — solo **+56.7%**; triple dilutes; PBO **0.6→0.5** |
| 2026-12-29 | bollinger_z alpha + PBO arm | _pending_ | `done` — solo **+95.3%**; triple dilutes; PBO holds **0.6** |
| 2026-12-29 | resid min_rel_volume=0.4 champion | _pending_ | `done` — **+1150.7%** / WF **5/5**; impact **+1117.3%**; us50 **+691.8%** |
| 2026-12-29 | PBO grid +atr_breakout; promote-check | _pending_ | `done` — PBO **0.6** OOS **100%**; checklist ok, never auto-ready |
| 2026-12-29 | atr_breakout alpha | _pending_ | `done` — solo **+119.7%**; triple dilutes dual |
| 2026-12-29 | sa lb15–19 recheck on scale29 | _pending_ | `blocked` — all trail lb17 dual (**best lb18 +1075%**) |
| 2026-12-29 | PBO grid +overnight_gap control | _pending_ | `done` — 16 trials; PBO holds **0.7** OOS **100%** |
| 2026-12-29 | overnight_gap alpha | _pending_ | `done` — solo **−12.2%**; triple dilutes dual |
| 2026-12-29 | blend min_conviction AND-gate | _pending_ | `done` — capability; resid∧CLV/ER trail (**+619%** / **+605%**) |
| 2026-12-29 | skip_days Spec field; skip21 grid trial | _pending_ | `done` — field ships; skip21 arm omitted (PBO **0.9**); CLV blend blocked |
| 2026-12-29 | momentum skip_days capability | _pending_ | `done` — skip0 **+326.7%** > skip21 **+316.5%**; no flip |
| 2026-12-29 | CLV lb10 PBO arm + mom60 hold | _pending_ | `done` — solo **+204.7%**; PBO holds **0.7**; mom60 necessary |
| 2026-12-29 | close_location + true-high donchian | _pending_ | `done` — CLV solo **+191%**; don high **+94%**; PBO **0.7** |
| 2026-12-29 | prune mom_lb120_tilt0.5 from PBO | _pending_ | `done` — PBO **0.9→0.7**; OOS **100%** |
| 2026-12-29 | PBO grid +relative_volume arm | _pending_ | `done` — 15 trials; PBO **0.9** OOS **100%** |
| 2026-12-29 | relative_volume thrust alpha | _pending_ | `done` — solo **+18.5%**; triple dilutes dual |
| 2026-12-29 | resid min_rel_volume + topk recheck | _pending_ | `done` — capability; relvol0.5 **+1129.6%** trails; tk local max |
| 2026-12-29 | resid min_efficiency_ratio gate | _pending_ | `done` — capability; miner10 **+646%** trails |
| 2026-12-29 | replace sa with ER/donchian | _pending_ | `blocked` — **+388%** / **+362%** trail badly |
| 2026-12-29 | prune resid collinear PBO arms | _pending_ | `done` — 14 trials; PBO still **0.9** OOS **100%** |
| 2026-12-29 | PBO grid +donchian +ER arms | _pending_ | `done` — 17 trials; PBO **0.9** OOS **100%** |
| 2026-12-29 | efficiency_ratio (Kaufman ER) | _pending_ | `done` — solo **+161.8%**; dilutes dual (triple/blend) |
| 2026-12-29 | donchian breakout alpha | _pending_ | `done` — new model; solo **+99.2%**; triple dilutes dual |
| 2026-12-29 | blend equal_weight top_k | _pending_ | `done` — capability; resid EW **+1116.4%** trails conviction |
| 2026-12-29 | resid require_abs_positive gate | _pending_ | `done` — capability; matched **+1148.2%** (non-binding); no flip |
| 2026-12-29 | resid skip_days + dual-horizon probe | _pending_ | `done` — capability ships; skip2 **+1043.8%** trails; dualhl best **+1056%** |
| 2026-12-29 | resid scale=0.29 champion | _pending_ | `done` — **+1148.2%** / WF **5/5**; impact **+1115.1%**; us50 **+693.6%** |
| 2026-12-29 | resid+abs in-sleeve blends | _pending_ | `blocked` — 70/30–95/5 all trail pure resid (**best +1140.8%**) |
| 2026-12-29 | maxdd± / gross1.1 | _pending_ | `blocked` — matched **+1143.3%** (limits non-binding); no flip |
| 2026-12-29 | hl126 dynamic allocators | _pending_ | `blocked` — scorecard/invvol/feed trail static 57/43 |
| 2026-12-29 | dual-abs reintro on hl126 | _pending_ | `blocked` — abs10/15 trail (**+1088%** / **+1060%**) |
| 2026-12-29 | mean_reversion EWM halflife | _pending_ | `done` — capability ships; tiny sleeve trails |
| 2026-12-29 | us30 universe + champ smoke | _pending_ | `done` — us30 YAML; champ **+496.8%** / WF **5/5** |
| 2026-12-29 | resid inv_vol20 on hl126 | _pending_ | `blocked` — **+598%** trails |
| 2026-12-29 | pair_distance EWM halflife | _pending_ | `done` — capability ships; tiny sleeve trails dual |
| 2026-12-29 | pead5 sleeve | _pending_ | `blocked` — **+1015%** trails champ |
| 2026-12-29 | max_adv_pct=0.10 on champion | _pending_ | `done` — matched **+1143.3%**; free volume-cap realism |
| 2026-12-29 | risk overlays (halve/vol/beta) | _pending_ | `blocked` — overlays trail or no-op; do not flip matched halve25 |
| 2026-12-29 | resid+meanrev blend sleeve | _pending_ | `blocked` — multi-model resid/mr 80/20 trails (**+893%**) |
| 2026-12-29 | hl126 maxpos/sa-scale micro | _pending_ | `blocked` — maxpos42/44/46 and sa scale 0.09/0.11 trail |
| 2026-12-29 | sa EWM / simple resid / hl150 | _pending_ | `blocked` — sa EWM trails; confirm3 matched; simple/hl150 trail |
| 2026-12-29 | momentum confirm_days | _pending_ | `done` — capability ships (champ has no abs sleeve) |
| 2026-12-29 | hl126 weight/biweekly/spy-qqq | _pending_ | `blocked` — r54–60 trail; biweekly fails; spy+qqq resid trail |
| 2026-12-29 | distinct grid + stat_arb lb17 | _pending_ | `done` — TrialKind/stat_arb arm; PBO **0.9** OOS **100%** |
| 2026-12-29 | hl126 topk/abs/pair/qqq/comm | _pending_ | `blocked` — all trail; comm2× **+1140%** robust |
| 2026-12-29 | PBO champ arm → hl126/lb137 | _pending_ | `done` — DEFAULT_CHAMPION aligned; PBO **0.9** OOS **100%** |
| 2026-12-29 | hl126 neighbor probes | _pending_ | `blocked` — sa lb/scale/maxpos45/meanrev5 trail |
| 2026-12-29 | resid hl126 @ lb137 champion | _pending_ | `done` — **+1143.3%** / WF **5/5**; impact **+1110.8%**; us50 **+691.7%** |
| 2026-12-29 | resid hl climb 100→126 | _pending_ | `done` — stepwise flips; freeze at 126 after hl127 trails |
| 2026-12-29 | resid lb137 champion | _pending_ | `done` — **+1123.5%** / WF **5/5**; impact **+1091.4%**; us50 **+670.3%** WF **5/5** |
| 2026-12-29 | resid lb140/138 path | _pending_ | `done` — stepwise lb climb 130→140→138→137 |
| 2026-12-29 | resid confirm_days hysteresis | _pending_ | `done` — capability ships; matched champ on dual r57 (no flip) |
| 2026-12-29 | dual-r57 neighbor probes | _pending_ | `blocked` — abs5/resid hl/sa lb/maxpos± trail |
| 2026-12-29 | dual resid57/sa43 champion | _pending_ | `done` — **+954.4%** / WF **5/5**; impact **+924.3%**; us50 **+535.5%** WF **4/5** |
| 2026-12-29 | resid weight climb / drop abs | _pending_ | `done` — quad r26→r55 climb then dual r57 peaks; r60+ trails |
| 2026-12-29 | promote-check state schema | _pending_ | `done` — canonical `last_accepted` Decision + CPCV OOS rows |
| 2026-12-29 | post-916 neighbors/allocators | _pending_ | `blocked` — dual-resid/pair/regime/invvol/maxpos±/scales trail; costs robust |
| 2026-12-29 | dual-abs tk2 hl100/80 champion | _pending_ | `done` — **+916.5%** / WF **5/5**; impact **+891.1%**; us50 **+498.9%** |
| 2026-12-29 | dual-abs path tk5→tk3→tk2→hl80 | _pending_ | `done` — stepwise flips to **+890.3%** before slowhl100 |
| 2026-12-29 | dual-abs quad champion | _pending_ | `done` — **+776.4%** / WF **5/5** / OOS **10/10** flip; impact **+757.3%**; us50 **+462%** |
| 2026-12-29 | stat_arb EWM halflife | _pending_ | `done` — capability ships; grid trails simple sa (peak +542.5%) |
| 2026-12-29 | meanrev/neighbors batch | _pending_ | `blocked` — meanrev, resid hl/topk/scale, abs lb/scale/topk, weekly, sa QQQ/lb14 trail |
| 2026-12-29 | abs hl120 impact+us50 | _pending_ | `done` — **+745.1%** / us50 **+433.7%**; robust |
| 2026-12-29 | abs EWM hl → 120 | _pending_ | `done` — **CHAMPION FLIP** **+763.2%** / WF **5/5** |
| 2026-12-29 | abs topk9 impact+us50 | _pending_ | `done` — **+738.9%** / us50 **+438.6%**; robust |
| 2026-12-29 | abs top_k → 9 on sa43 | _pending_ | `done` — **CHAMPION FLIP** **+756.8%** / WF **5/5** |
| 2026-12-29 | sa43 alpha neighbors | _pending_ | `done` — sa lb/resid trail; abs topk9 flips |
| 2026-12-29 | sa w43 impact+us50 | _pending_ | `done` — **+727.6%** / us50 **+430.1%**; robust |
| 2026-12-29 | sa weight → 43% on maxpos43 | _pending_ | `done` — **CHAMPION FLIP** **+745.1%** / WF **5/5** |
| 2026-12-29 | maxpos43 impact+us50 | _pending_ | `done` — **+711.1%** / us50 **+420.1%**; robust |
| 2026-12-29 | max_position → 0.43 | _pending_ | `done` — **CHAMPION FLIP** **+726.6%** / WF **5/5** |
| 2026-12-29 | sa w39 impact+us50 | _pending_ | `done` — **+702.3%** / us50 **+418.6%**; robust |
| 2026-12-29 | sa weight → 39% on maxpos39 | _pending_ | `done` — **CHAMPION FLIP** **+717.4%** / WF **5/5** |
| 2026-12-29 | maxpos39 impact+us50 | _pending_ | `done` — **+685.4%** / us50 **+408.2%**; robust |
| 2026-12-29 | max_position → 0.39 | _pending_ | `done` — **CHAMPION FLIP** **+698.8%** / WF **5/5** |
| 2026-12-29 | sa w35 impact+us50 | _pending_ | `done` — **+676.0%** / us50 **+406.5%**; robust |
| 2026-12-29 | sa weight → 35% on maxpos35 | _pending_ | `done` — **CHAMPION FLIP** **+689.1%** / WF **5/5** |
| 2026-12-29 | maxpos35 impact+us50 | _pending_ | `done` — **+650.4%** / us50 **+392.4%**; robust |
| 2026-12-29 | max_position → 0.35 | _pending_ | `done` — **CHAMPION FLIP** **+660.9%** / WF **5/5** |
| 2026-12-29 | sa w30 impact+us50 | _pending_ | `done` — **+634.3%** / us50 **+388.2%**; robust |
| 2026-12-29 | sa weight → 30% on maxpos30 | _pending_ | `done` — **CHAMPION FLIP** **+644.7%** / WF **5/5** |
| 2026-12-29 | maxpos30 impact+us50 | _pending_ | `done` — **+608.4%** / us50 **+371.5%**; robust |
| 2026-12-29 | max_position 0.30 | _pending_ | `done` — **CHAMPION FLIP** **+617.0%** / WF **5/5** |
| 2026-12-29 | sa rtk2 hl/invvol/maxpos | _pending_ | `done` — hl/invvol trail; maxpos30 flips |
| 2026-12-29 | sa rtk2 scale/quad quality | _pending_ | `done` — scale± and quality5 all trail; no flip |
| 2026-12-29 | sa rtk2 biweekly/tilt/spread | _pending_ | `done` — biweekly fails; tilt noop; spread2x robust |
| 2026-12-29 | sa rtk2 impact+us50+weights | _pending_ | `done` — **+582.4%** / us50 **+364.6%**; 25% still peak |
| 2026-12-29 | sa w25 resid top_k=2 | _pending_ | `done` — **CHAMPION FLIP** **+589.7%** / WF **5/5** |
| 2026-12-29 | sa w25 impact+us50 | _pending_ | `done` — **+537.2%** / us50 **+360.0%**; robust |
| 2026-12-29 | sa lb17tk1 weight → 25% | _pending_ | `done` — **CHAMPION FLIP** **+543.6%** / WF **5/5** |
| 2026-12-29 | sa lb17tk1 impact+us50 | _pending_ | `done` — **+508.5%** / us50 **+343.5%**; robust |
| 2026-12-29 | triple statarb20 impact+us50 | _pending_ | `done` — **+360.4%** / us50 **+297.9%**; robust |
| 2026-12-29 | triple pair lb/topk/spread | _pending_ | `done` — lb20/topk5 local max; spread2x robust |
| 2026-12-29 | triple pair20 impact+us50 | _pending_ | `done` — **+350.7%** / us50 **+279.4%**; robust |
| 2026-12-29 | triple statarb lb17 topk1 | _pending_ | `done` — **CHAMPION FLIP** **+513.9%** / WF **5/5** |
| 2026-12-29 | statarb lb/topk frontier | _pending_ | `done` — peak lb17/topk1; concentration |
| 2026-12-29 | triple stat_arb 20% | _pending_ | `done` — **CHAMPION FLIP** **+362.8%** / WF **5/5** |
| 2026-12-29 | statarb weight frontier | _pending_ | `done` — peak 20%; 10–30 mapped |
| 2026-12-29 | triple pair_distance 20% | _pending_ | `done` — **CHAMPION FLIP** **+352.8%** / WF **5/5** |
| 2026-12-29 | pair weight frontier 5–25% | _pending_ | `done` — peak ~18–20% |
| 2026-12-29 | PBO champ arm → resid lb130 | _pending_ | `done` — DEFAULT_CHAMPION lb=130; process |
| 2026-12-29 | dual 42/58 abs/topk neighbors | _pending_ | `done` — abs lb130/hl120 + topk2/4 trail; no flip |
| 2026-12-29 | dual 42/58 impact+us50 | _pending_ | `done` — **+341.5%** / us50 **+272.5%**; robust |
| 2026-12-29 | dual lb130 weight → 42/58 | _pending_ | `done` — **CHAMPION FLIP** **+343.8%** / WF **5/5** |
| 2026-12-29 | dual lb130 impact+us50+weights | _pending_ | `done` — impact **+337.9%**; us50 **+257.6%**; weight reopened |
| 2026-12-29 | dual 35/65 resid lb=130 | _pending_ | `done` — **CHAMPION FLIP** **+340.0%** / WF **5/5** |
| 2026-12-29 | dual 35/65 resid lb frontier | _pending_ | `done` — 90–150 mapped; peak 130 |
| 2026-12-29 | dual 35/65 pead/spread/qqq | _pending_ | `done` — pead/qqq trail; spread2x robust |
| 2026-12-29 | triple/hl/biweekly vs 35/65 | _pending_ | `done` — meanrev/quality/hl120/biweekly all trail; no flip |
| 2026-12-29 | dual 35/65 abs topk/scale | _pending_ | `done` — topk8/12 + scale35 all trail; no flip |
| 2026-12-29 | dual 35/65 impact+us50 | _pending_ | `done` — **+324.2%** / us50 **+253.7%**; robust |
| 2026-12-29 | dual topk3 weight → 35/65 | _pending_ | `done` — **CHAMPION FLIP** **+326.2%** / WF **5/5** |
| 2026-12-29 | dual topk3 weight frontier | _pending_ | `done` — 20→50 mapped; peak 35/65 |
| 2026-12-29 | dual topk3 impact+us50 | _pending_ | `done` — **+316.5%** / us50 **+234.9%**; robust |
| 2026-12-29 | dual resid top_k=3 | _pending_ | `done` — **CHAMPION FLIP** **+318.3%** / WF **5/5** |
| 2026-12-29 | resid top_k neighborhood | _pending_ | `done` — 2/4/7 trail; 3 local max |
| 2026-12-29 | dual topk5 impact+us50 | _pending_ | `done` — **+295.0%** / us50 **+207.8%**; robust |
| 2026-12-29 | dual topk5 impact+us50 | _pending_ | `done` — **+295.0%** / us50 **+207.8%**; robust |
| 2026-12-29 | dual 25/75 resid top_k=5 | _pending_ | `done` — **CHAMPION FLIP** **+296.5%** / WF **5/5** |
| 2026-12-29 | dual 25/75 abs tilt=0.9 | _pending_ | `done` — **+276.2%** / WF **5/5**; no flip |
| 2026-12-29 | prune collinear EWM PBO arms | _pending_ | `done` — PBO **1.0→0.9**; OOS 100% |
| 2026-12-29 | research gate PBO refresh | _pending_ | `done` — OOS 100%; PBO 1.0 inflated |
| 2026-12-29 | dual 25/75 abs top_k=12 | _pending_ | `done` — **+289.9%** / WF **5/5**; no flip |
| 2026-12-29 | dual 25/75 2× commission | _pending_ | `done` — **+295.3%** / WF **5/5**; robust |
| 2026-12-29 | dual 25/75 abs EWM80 | _pending_ | `done` — **+287.7%** / WF **5/5**; no flip |
| 2026-12-29 | dual 25/75 abs lb90 | _pending_ | `done` — **+272.6%** / WF **4/5**; no flip |
| 2026-12-29 | dual 25/75 2× spread | _pending_ | `done` — **+290.2%** / WF **5/5**; robust |
| 2026-12-29 | dual 25/75 abs top_k=8 | _pending_ | `done` — **+290.6%** / WF **5/5**; no flip |
| 2026-12-29 | distinct mom EWM scale30 | _pending_ | `done` — process; PBO arm + `_fund_for` scale |
| 2026-12-29 | dual s30 25/75 peak | _pending_ | `done` — **CHAMPION FLIP** **+295.9%** / WF **5/5** |
| 2026-12-29 | weight frontier 55→25/75 | _pending_ | `done` — cascade flips; stop weight sweeps |
| 2026-12-29 | dual 25/75 impact+us50 | _pending_ | `done` — **+294.4%** / us50 **+191.8%**; robust |
| 2026-12-29 | dual s30 55/45 weights | _pending_ | `done` — **CHAMPION FLIP** **+291.5%** / WF **5/5** |
| 2026-12-29 | dual s30 2× spread | _pending_ | `done` — **+284.6%** / WF **5/5**; robust |
| 2026-12-29 | dual resid scale=0.35 | _pending_ | `done` — **+290.3%** ≈ champ; no flip |
| 2026-12-29 | dual abs-mom scale=0.35 | _pending_ | `done` — **+288.0%** / WF **5/5**; no flip |
| 2026-12-29 | dual s30 us50 smoke | _pending_ | `done` — **+191.2%** / WF **5/5**; still ≫ SPY |
| 2026-12-29 | dual s30 2× impact | _pending_ | `done` — **+288.9%** / WF **5/5**; robust |
| 2026-12-29 | dual abs-mom scale=0.30 | _pending_ | `done` — **CHAMPION FLIP** **+290.3%** / WF **5/5** |
| 2026-12-29 | momentum `scale` param | _pending_ | `done` — feature enabling abs-mom hard map |
| 2026-12-29 | dual EWM + inv_vol resid | _pending_ | `done` — **+258.4%** / WF **5/5**; no flip |
| 2026-12-29 | triple EWM+meanrev | _pending_ | `done` — **+274.3%** / WF **5/5**; no flip |
| 2026-12-29 | ROADMAP research verify | _pending_ | `done` — process docs |
| 2026-12-29 | champ dual-sleeve status | _pending_ | `done` — process; lists both sleeves |
| 2026-12-29 | solo EWM abs-mom | _pending_ | `done` — **+274.5%** / WF **5/5**; no flip |
| 2026-12-29 | dual EWM 2× spread | _pending_ | `done` — **+276.9%** / WF **5/5**; robust |
| 2026-12-29 | dual EWM us50 smoke | _pending_ | `done` — **+179.5%** / WF **5/5**; still ≫ SPY |
| 2026-12-29 | dual EWM 2× impact | _pending_ | `done` — **+281.0%** / WF **5/5**; robust |
| 2026-12-29 | dual EWM abs-mom + residmom | _pending_ | `done` — **CHAMPION FLIP** **+282.4%** / WF **5/5** |
| 2026-12-29 | momentum `halflife_days` | _pending_ | `done` — process/feature for EWM abs-mom |
| 2026-12-29 | ewm100 2× spread stress | _pending_ | `done` — **+275.6%** / WF **5/5**; robust |
| 2026-12-29 | ewm100 residual vs IWM | _pending_ | `done` — **+260.2%** / WF **5/5**; no flip |
| 2026-12-29 | scoreboard verify schema | _pending_ | `done` — process; legacy+verify keys |
| 2026-12-29 | ewm100 biweekly | _pending_ | `done` — **+201.1%** / WF **3/5**; no flip |
| 2026-12-29 | dual ewm100+absmom 60/40 | _pending_ | `done` — **+274.0%** / WF **5/5**; no flip |
| 2026-12-29 | ewm100 residual vs QQQ | _pending_ | `done` — **+262.4%** / WF **5/5**; no flip |
| 2026-12-29 | RSI skill → research verify | _pending_ | `done` — process docs |
| 2026-12-29 | ewm100 soft tilt=0.8 | _pending_ | `done` — **+247.7%** / WF **5/5**; no flip |
| 2026-12-29 | ewm100 lookback=150 | _pending_ | `done` — **+260.5%** / WF **5/5**; no flip |
| 2026-12-29 | research verify CLI | _pending_ | `done` — process; smoke PROMOTE False |
| 2026-12-29 | ewm100 lookback=90 | _pending_ | `done` — **+297.0%** / WF **4/5**; no flip |
| 2026-12-29 | EWM hl=120 scale30 | _pending_ | `done` — **+280.0%** / WF **5/5**; no flip |
| 2026-12-29 | ewm100 scale=0.35 | _pending_ | `done` — **+276.5%** / WF **5/5**; no flip |
| 2026-12-29 | ewm100 us50 smoke | _pending_ | `done` — **+184.8%** / WF **5/5**; still ≫ SPY |
| 2026-12-29 | ewm100 impact stress | _pending_ | `done` — **+273.7%** / WF **5/5**; still ≫ SPY |
| 2026-12-29 | EWM hl=100 scale30 top_k=10 — **CHAMPION FLIP** | _pending_ | `done` — **+281.6%** / WF **5/5** / OOS **10/10** |
| 2026-12-29 | max_position_pct=0.20 | _pending_ | `done` — **+261.6%** / WF **5/5**; no flip |
| 2026-12-29 | soft tilt=0.9 on s30topk10 | _pending_ | `done` — **+257.4%** / WF **5/5**; no flip |
| 2026-12-29 | dual s30topk10+absmom | _pending_ | `done` — **+264.0%** / WF **5/5**; no flip |
| 2026-12-29 | scale30 top_k=10 impact stress | _pending_ | `done` — **+270.4%** / WF **5/5**; still ≫ SPY |
| 2026-12-29 | EWM80 scale=0.30 top_k=10 — **CHAMPION FLIP** | _pending_ | `done` — **+278.6%** / WF **5/5** / OOS **10/10** |
| 2026-12-29 | champ CLI mandate params | _pending_ | `done` — surfaces EWM/scale/top_k; process |
| 2026-12-29 | top_k=10 us50 smoke | _pending_ | `done` — **+187.3%** / WF **5/5**; still ≫ SPY |
| 2026-12-29 | top_k=12 vs champ 10 | _pending_ | `done` — **+270.3%** / WF **5/5**; no flip |
| 2026-12-29 | dual topk10+absmom 60/40 | _pending_ | `done` — **+261.3%** / WF **5/5**; no flip |
| 2026-12-29 | top_k=10 impact-hi stress | _pending_ | `done` — **+267.5%** / WF **5/5**; still ≫ SPY |
| 2026-12-29 | EWM80s25 top_k=10 — **CHAMPION FLIP** | _pending_ | `done` — **+275.4%** / WF **5/5** / OOS **10/10** |
| 2026-12-29 | EWM80s25 + inv_vol_ref | _pending_ | `done` — **+233.6%** / WF **5/5**; no flip |
| 2026-12-29 | EWM80s25 impact+dual stress | _pending_ | `done` — impact **+259.9%**; dual **+254.8%** no flip |
| 2026-12-29 | EWM80 scale=0.25 — **CHAMPION FLIP** | _pending_ | `done` — **+267.3%** / WF **5/5**; scale15 no flip |
| 2026-12-29 | EWM80 impact-hi stress | _pending_ | `done` — **+253.9%** / WF **5/5**; still ≫ SPY |
| 2026-12-29 | dual EWM80+absmom 60/40 | _pending_ | `done` — **+251.1%** / WF **5/5**; no flip |
| 2026-12-29 | residmom EWM hl=80 — **CHAMPION FLIP** | _pending_ | `done` — **+261.2%** / WF **5/5**; hl=40 no flip |
| 2026-12-29 | residmom EWM hl=60 — **CHAMPION FLIP** | _pending_ | `done` — **+258.7%** / WF **5/5** / OOS **10/10** |
| 2026-12-29 | residmom EWM hl=20 | _pending_ | `done` — dial + **+183.5%** / WF **4/5**; no flip |
| 2026-12-29 | in-sleeve residmom+mom blend | _pending_ | `done` — **+226.9%** / WF **4/5**; no flip |
| 2026-12-29 | research scoreboard CLI | _pending_ | `done` — `aihf research scoreboard`; process |
| 2026-12-29 | dual residmom+quality 60/40 | _pending_ | `done` — **+225.5%** / WF **5/5**; no flip |
| 2026-12-29 | dual residmom+meanrev 60/40 | _pending_ | `done` — **+233.5%** / WF **5/5**; no flip |
| 2026-12-29 | monthly residmom lb252 hard | _pending_ | `done` — **+209.9%** / WF **4/5**; no flip |
| 2026-12-29 | research champ status CLI | _pending_ | `done` — `aihf research champ`; process |
| 2026-12-29 | Dual micro weight sweep | _pending_ | `done` — plateau **~+237.6%**; stop weight-tuning; no flip |
| 2026-12-29 | Static dual weight sweep | _pending_ | `done` — 60/40 tops sweep at **+237.6%**; still ~0.6pp under champ |
| 2026-12-29 | Dual residmom+abs-mom static 60/40 | _pending_ | `done` — **+237.6%**; WF 5/5; closest multi-pod (~0.6pp); no flip |
| 2026-12-29 | Dual residmom+abs-mom scorecard | _pending_ | `done` — **+236.8%**; WF 5/5; trails llm_cio slightly; no flip |
| 2026-12-29 | Dual residmom/abs-mom 70/30 | _pending_ | `done` — **+236.4%**; WF 4/5; trails 60/40+cio; no flip |
| 2026-12-29 | Dual residmom+abs-mom llm_cio | _pending_ | `done` — **+237.0%**; WF 5/5; closest multi-pod; no flip |
| 2026-12-29 | Dual residmom/abs-mom 85/15 | _pending_ | `done` — **+235.6%**; WF 4/5; worse than 60/40 blend; no flip |
| 2026-12-29 | Dual residmom+abs-mom monthly | _pending_ | `done` — **+236.7%**; WF 5/5; near miss; better 2022; no flip |
| 2026-12-29 | Residmom quarterly hard | _pending_ | `done` — **+176.7%**; WF 4/5; monthly stays sweet spot; no flip |
| 2026-12-29 | Abs-mom monthly hard tilt | _pending_ | `done` — **+232.1%**; WF 4/5; trails residmom champ; no flip |
| 2026-12-29 | Regime confirm_days hysteresis | _pending_ | `done` — dial ships; confirm=5 dual **+190%** WF 3/5; no flip |
| 2026-12-29 | FOMC decision calendar hints | _pending_ | `done` — `paper schedule` exposes FOMC days; messaging only |
| 2026-12-29 | Monthly residmom tilt=0.9 | _pending_ | `done` — **+228.5%**; WF 5/5; better risk; trails return; no flip |
| 2026-12-29 | Dual residmom + market_regime | _pending_ | `done` — **+218.6%** / Sharpe **1.38** / DD **18.7%**; WF 4/5; no flip |
| 2026-12-29 | Residmom residual vs IWM | _pending_ | `done` — **+192.5%**; WF 4/5 (2021 miss); no flip |
| 2026-12-29 | Monthly residmom lb150 hard | _pending_ | `done` — **+216.5%**; WF 4/5; no flip (120d stays) |
| 2026-12-29 | Paper promote-check dry-run CLI | _pending_ | `done` — `aihf research promote-check`; never auto-deploys |
| 2026-12-29 | top_k=8 + champ impact stress | _pending_ | `done` — top8 **+249%** WF 4/5 no flip; stress **+231.5%** still beats SPY |
| 2026-12-29 | Champ us50 universe smoke | _pending_ | `done` — us50 **+150.9%** beats SPY; WF 4/5; keep us20 primary |
| 2026-12-29 | Blend top_k concentration | _pending_ | `done` — `top_k` dial ships; top5 **+244%**; WF 4/5; no flip |
| 2026-12-29 | Monthly hard residmom scale=0.10 | _pending_ | `done` — **+221.3%**; WF 5/5; trails return; no flip |
| 2026-12-29 | Monthly hard residmom scale=0.30 | _pending_ | `done` — **+229.8%**; WF 4/5; softer scale dilutes; no flip |
| 2026-12-29 | Dual monthly residmom+statarb | _pending_ | `done` — **+234.0%**; WF 4/5; better risk; no flip |
| 2026-12-29 | Residmom residual vs QQQ | _pending_ | `done` — **+227.7%**; WF 4/5; no flip (SPY residual stays champ) |
| 2026-12-29 | LLM CIO allocator mode | _pending_ | `done` — `mode=llm_cio` ships; dual trial **+224.2%**; WF 5/5; no flip |
| 2026-12-29 | Monthly residmom lb90 hard | _pending_ | `done` — **+290.4%** hotter; WF 4/5 (2025 miss); **no flip** |
| 2026-12-29 | Monthly tilt=1.0 + inv-vol | _pending_ | `done` — **+214.8%** / Sharpe 1.22 / DD 22.8%; risk dial; no flip |
| 2026-12-29 | Distinct grid monthly tilt=1.0 | _pending_ | `done` — PBO **70%**; OOS **10/10**; median excess **+33.3%** |
| 2026-12-29 | Monthly residmom tilt=1.0 | _pending_ | `done` — **FLIP champion** **+238.2%**; WF 5/5 (2022 −9.5%); OOS 10/10 |
| 2026-12-29 | Distinct grid monthly tilt=0.7 | _pending_ | `done` — PBO **60%**; OOS **10/10**; median excess **+26.9%** |
| 2026-12-29 | Monthly residmom tilt=0.7 | _pending_ | `done` — **FLIP champion** **+219.4%**; WF 5/5; OOS 10/10 |
| 2026-12-29 | Biweekly rebalance cadence | _pending_ | `done` — cadence ships; residmom **+212%**; WF 4/5; no flip |
| 2026-12-29 | Monthly residmom + inv-vol | _pending_ | `done` — **+209%** / Sharpe 1.29; risk dial; no flip |
| 2026-12-29 | Distinct grid monthly champion | _pending_ | `done` — PBO **60%**; OOS **10/10**; median excess **+25.1%** |
| 2026-12-29 | Residmom monthly rebalance | _pending_ | `done` — **FLIP champion** **+213.6%**; WF 5/5; OOS 10/10 |
| 2026-12-29 | Scorecard CIO on residmom+statarb | _pending_ | `done` — **+209.6%** thin edge; WF 4/5; no flip |
| 2026-12-29 | Higher min_trade_pct clamp | _pending_ | `done` — **+188.7%**; fewer orders; WF 5/5; no flip |
| 2026-12-29 | Residmom + quality feed dual | _pending_ | `done` — **+205.9%**; WF 4/5; no flip |
| 2026-12-29 | NYSE early-close calendar hints | _pending_ | `done` — `paper schedule` suggests 13:30 ET on half-days |
| 2026-12-29 | Champion 2x impact cost stress | _pending_ | `done` — **+205.8%** still beats SPY; costs ~2× |
| 2026-12-29 | Distinct grid + pair + residmom lb60 | _pending_ | `done` — PBO **60%**; champ OOS **10/10** |
| 2026-12-29 | Dual residmom 120+60 feed | _pending_ | `done` — **+215.2%** hotter; WF 4/5; **no flip** |
| 2026-12-29 | Denser us20 pair peer map | _pending_ | `done` — pair **+202.3%** (was +196.8%); still no flip |
| 2026-12-29 | Residmom lookback-60 challenger | _pending_ | `done` — **+223%** hotter; WF 4/5; **no flip** |
| 2026-12-29 | Slack/Discord notify payload formats | _pending_ | `done` — `HEDGE_FUND_NOTIFY_FORMAT`; process |
| 2026-12-29 | Pair-distance fixed-peer alpha | _pending_ | `done` — **+196.8%** vs SPY; WF 4/5; ship-only |
| 2026-12-29 | Flip gate requires ≥ full-sample return | _pending_ | `done` — process fix from inv-vol lesson |
| 2026-12-29 | Residmom inv-vol hard scale | _pending_ | `done` — **+204.9%** / Sharpe 1.29; better risk; **no flip** |
| 2026-12-29 | Dual residmom + stat_arb feed | _pending_ | `done` — **+208.4%** trails champ; WF 4/5; no flip |
| 2026-12-29 | Opt-in paper tick digest notify | _pending_ | `done` — `HEDGE_FUND_NOTIFY_ON_TICK`; process slice |
| 2026-12-29 | Residmom in distinct PBO grid | _pending_ | `done` — DEFAULT_CHAMPION updated; PBO **50%**; OOS **10/10** |
| 2026-12-29 | Residual momentum vs SPY | _pending_ | `done` — **FLIP champion** **+208.6%**; WF 5/5; CPCV OOS 10/10 |
| 2026-12-29 | Dual mom + stat_arb feed_winners | _pending_ | `done` — **+208.1%** vs SPY (hotter full-sample); WF 4/5; **no flip** |
| 2026-12-29 | NYSE holiday calendar + `paper schedule` | _pending_ | `done` — next-close skips holidays; process slice |
| 2026-12-29 | Regime + realized-vol cap | _pending_ | `done` — **+114.9%** vs SPY; ≈ plain regime; vol dial ships |
| 2026-12-29 | Stat-arb residual vs SPY | _pending_ | `done` — **+205.5%** vs SPY; WF 4/5; ship-only, no flip |
| 2026-12-29 | Market-regime SPY-trend gate | _pending_ | `done` — **+113.3%** vs SPY; WF 4/5; cash risk-off; no flip |
| 2026-12-29 | Multi-pod strategy generator (`--multi-pod`) | _pending_ | `done` — one fund, many sleeves from analyst set |
| 2026-12-29 | Fisher · Pabrai · Taleb · Jhunjhunwala agents | _pending_ | `done` — second ROADMAP persona row complete |
| 2026-12-29 | Strategy generator (`aihf research generate`) | _pending_ | `done` — analysts × param grids → candidate YAML |
| 2026-12-29 | Bill Ackman + Aswath Damodaran LLM agents | _pending_ | `done` — ROADMAP row complete for Wood/Burry/Ackman/Damodaran |
| 2026-12-29 | Cathie Wood + Michael Burry LLM agents | _pending_ | `done` — registry + PIT prompts; process slice (no alpha gate) |
| 2026-12-29 | Ollama local LLM provider | _pending_ | `done` — `llama3.2` via `http://127.0.0.1:11434/v1`; no cloud key |
| 2026-12-29 | Feed-winners DD-cut tier | _pending_ | `done` — `cut_drawdown_pct`; same 5y as plain feed here; no flip |
| 2026-12-29 | Feed-winners dynamic allocator | _pending_ | `done` — mode ships; dual-sleeve **+200.8%** vs SPY; WF 4/5; no flip |
| 2026-12-29 | Inverse-vol sleeve allocator | _pending_ | `done` — mode ships; dual-sleeve **+201.7%** vs SPY; WF 4/5; no flip |
| 2026-12-29 | Webhook on tick_failed + runner gap | _pending_ | `done` — `notify_logged`; gaps and tick failures pulse without blocking |
| 2026-12-29 | Optional webhook notify on halt/resume | _pending_ | `done` — `HEDGE_FUND_NOTIFY_WEBHOOK`; soft-fail + notify_error event |
| 2026-12-29 | `aihf paper heartbeat` observability pulse | _pending_ | `done` — events.jsonl + JSON NAV/due/halt |
| 2026-12-29 | `aihf paper due` cron probe | _pending_ | `done` — exit 0/1 + JSON session; halt-aware |
| 2026-12-29 | `aihf research gate` CLI + MR in distinct grid | _pending_ | `done` — research-lab entrypoint; validation ROADMAP ✅ |
| 2026-12-29 | Mean-reversion alpha (5d tilt=0.5) | _pending_ | `done` — **+200.6%** vs SPY; WF 4/5; ship-only, no champion flip |
| 2026-12-29 | lb60 challenger CPCV + WF gate | _pending_ | `done` — **no flip**; lb60 WF 4/5 vs lb120 5/5 despite hotter full-sample |
| 2026-12-29 | Distinct PBO trial grid (lookbacks + poles + quality) | _pending_ | `done` — PBO **50%** (was 90% collinear); champion OOS beat-SPY **10/10**; lb60 full-sample +232% not promoted |
| 2026-12-29 | Quality long-hold 5y verify (us50, LLM off) | _local_ | `done` — fund **+171.2%** vs SPY **+98.1%**; trails momentum **+207.4%** and us20 BH **~+235%**; not promoted |
| 2026-12-29 | CPCV/PBO validation gate + us20 tilt report | _pending_ | `done` — OOS beat-SPY **10/10**; PBO 90% on collinear tilts (see lesson) |
| 2026-12-29 | EW–momentum hybrid tilt=0.5 (2025 fix) | _pushed_ | `done` — 5y **+207.4%**; WF **5/5** (2025 +20.2% vs SPY +18%) |
| 2026-12-28 | Hard-winner momentum on us20 | _pushed_ | `done` — fund **+207.4%** vs SPY +98.1%; WF 4/5 years (miss 2025) |
| 2026-12-28 | Widen us20 + lookback 120d + DD 35% | _pushed_ | `done` — fund **+193.9%** vs SPY +98.1%; Sharpe 1.27, Max DD 22.1% |
| 2026-12-28 | Raise DD cap to 50%, drop halve (risk diagnostic) | _pushed_ | `done` — fund **+236.1%** vs SPY +98.1% (excess +138%); beat SPY |
| 2026-12-28 | Long-only soft momentum (no shorts) | _blocked push_ | `open` — fund +25.5% vs SPY +98.1% (beats L/S +4.6%; not SPY) |
| 2026-12-28 | 5y baseline: momentum L/S vs SPY (Futu) | _local_ | `open` — fund +4.6% vs SPY +98.1%; did not beat |
| _—_ | _scaffold_ | _—_ | `open` (memory bootstrap) |

## 2026-12-29 08:52 UTC — cycle 457 KEEP ols_ir_fast
- Idea: shorter-lookback OLS IR (half-life ~60d vs ols_ir ~126d) — faster residual information ratio
- Verify: fund +250.9% vs SPY +116.9%; WF 4/6 OOS 100%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm
- Champion unchanged (dual resid+sa)

## 2026-12-29 09:00 UTC — cycle 458 KEEP ols_sortino
- Idea: beta-residual Sortino (mean resid / downside_dev) — downside-aware cousin of ols_ir
- Verify: fund +179.7% vs SPY ~+116.9%; WF 4/6 OOS 90%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm
- Champion unchanged (dual resid+sa)

## 2026-12-29 09:08 UTC — cycle 459 KEEP resid_slope
- Idea: linear slope of beta residuals gated on +mean — residual trend acceleration cousin
- Verify: fund +171.3% vs SPY ~+116.9%; WF 3/6 OOS 60%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm
- Champion unchanged (dual resid+sa)

## 2026-12-29 09:10 UTC — cycle 460 omit resid_pos_frac
- Idea: fraction of +beta-residual days gated on +mean
- Verify: fund +32.4% vs SPY ~+116.9%; WF 2/6 OOS 30%; PROMOTE False → omit (loses SPY)
- Signal kept in registry for distinct-grid completeness; no DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 09:10 UTC — cycle 461 omit resid_vol_contract
- Idea: short/long residual-vol ratio < 0.85 with +mean residual
- Verify: fund −6.2% vs SPY ~+116.9%; WF 5/6 OOS 10%; PROMOTE False → omit

## 2026-12-29 09:18 UTC — cycle 462 KEEP resid_sum
- Idea: sum of beta residuals over 21d (cumulative idio drift)
- Verify: fund +305.2% vs SPY ~+116.9%; WF 5/6 OOS 100%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm
- Champion unchanged (dual resid+sa)

## 2026-12-29 09:25 UTC — cycle 463 KEEP resid_ewm
- Idea: EWM mean of beta residuals (hl=10 over 63d window)
- Verify: fund +357.6% vs SPY ~+116.9%; WF 4/6 OOS 100%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 09:33 UTC — cycle 464 KEEP resid_median
- Idea: median of beta residuals (robust location)
- Verify: fund +201.2% vs SPY ~+116.9%; WF 3/6 OOS 80%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 09:34 UTC — cycle 465 omit resid_sum63
- Idea: 63d cumulative beta residual (long cousin of resid_sum 21d)
- Verify: fund +7.4% vs SPY ~+116.9%; WF 4/6 OOS 10%; PROMOTE False → omit

## 2026-12-29 09:41 UTC — cycle 466 KEEP resid_sum10
- Idea: 10d cumulative beta residual (ultra-short cousin of resid_sum)
- Verify: fund +207.4% vs SPY ~+116.9%; WF 3/6 OOS 60%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 09:42 UTC — cycle 467 omit ols_calmar
- Idea: mean(beta resid) / max_dd(cum resid)
- Verify: fund −4.6% vs SPY ~+116.9%; WF 1/6 OOS 0%; mostly abstains → omit

## 2026-12-29 09:50 UTC — cycle 468 KEEP vol_resid_sum
- Idea: resid_sum gated on elevated relative volume
- Verify: fund +187.4% vs SPY ~+116.9%; WF 4/6 OOS 90%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 09:57 UTC — cycle 469 KEEP resid_delta
- Idea: acceleration of residual sum (recent 10d − prior 10d)
- Verify: fund +221.5% vs SPY ~+116.9%; WF 3/6 OOS 70%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 09:58 UTC — cycle 470 omit resid_ewm5
- Idea: EWM residual mean with hl=5 (faster than resid_ewm hl=10)
- Verify: fund +10.0% vs SPY ~+116.9%; WF 3/6 OOS 10%; PROMOTE False → omit

## 2026-12-29 10:12 UTC — cycle 471 KEEP resid_trim
- Idea: 20% trimmed mean of beta residuals
- Verify: fund +291.2% vs SPY ~+116.9%; WF 4/6 OOS 90%; PROMOTE False
- PBO=0.2 (≤0.2) → KEEP signal + DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 10:26 UTC — cycle 472 omit resid_winsor
- Idea: winsorized (10/90) mean of beta residuals
- Verify: fund +253.4% vs SPY ~+116.9%; WF 5/6 OOS 80%; PROMOTE False
- PBO=0.3 (>0.2) with arm → omit; removed DEFAULT_DISTINCT_TRIALS arm (PBO restored)

## 2026-12-29 10:40 UTC — cycle 473 omit resid_hmean
- Idea: tanh-damped soft residual mean
- Verify: fund +286.2% vs SPY ~+116.9%; WF 5/6 OOS 90%; PROMOTE False
- PBO=0.3 (>0.2) with arm → omit; removed DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 10:54 UTC — cycle 474 omit resid_iqr
- Idea: mean(beta resid) / IQR
- Verify: fund +208.2% vs SPY ~+116.9%; WF 5/6 OOS 80%; PROMOTE False
- PBO=0.3 (>0.2) with arm → omit; removed DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 10:55 UTC — cycle 475 omit resid_breakout
- Idea: cum residual near lookback high (idio breakout)
- Verify: fund +2.2% vs SPY ~+116.9%; WF 3/6 OOS 10%; PROMOTE False → omit

## 2026-12-29 11:09 UTC — cycle 476 omit beta_resid_sum
- Idea: falling short/long beta + positive 21d residual sum
- Verify: fund +272.4% vs SPY ~+116.9%; WF 5/6 OOS 100%; dd=23.5%; PROMOTE False
- PBO=0.3 (>0.2) with arm → omit; removed DEFAULT_DISTINCT_TRIALS arm

## 2026-12-29 11:11 UTC — cycle 477 omit low_beta_mom
- Idea: 63d momentum gated on beta ≤ 0.85 (diversify off resid magnitude)
- Verify: fund +10.1% vs SPY ~+116.9%; WF 4/6 OOS 20%; PROMOTE False → omit

## 2026-12-29 11:12 UTC — cycle 478 omit rs_vol
- Idea: excess return vs SPY gated on elevated relative volume
- Verify: fund +88.3% vs SPY ~+116.9%; WF 4/6 OOS 40%; PROMOTE False → omit
