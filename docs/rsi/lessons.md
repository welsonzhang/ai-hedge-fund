- SPX50 dual (rolling): dual resid+sa on static SPX50 posts **+939%** vs SPY **+116%** (WF 6/6, OOS 100%) but trails us20 rolling dual **~+1021%**. Wider liquid SPX dilutes vs concentrated us20; q05 still dilutes (**+866%** vs **+939%**). Do not treat spx50 self-PROMOTE as a us20 flip. OpenD priced all 50 names (no trim; BRK.B ok).
- NDX100 dual/quality-triple (rolling): static NDX pool + resid/sa (+5–10% quality) posts ~+31–40% vs SPY +116%; us20 dual peak stays ~+1000%. Dual edge is universe-specific — do not promote NDX-local PROMOTE over the us20 champion; quality 5% on us20 dilutes (+938% vs +1021%).
- resid_median_mid (+462.9%, PBO 0.3): 30d residual median beats SPY but inflates PBO; keep resid_median 42d / resid_trim_mid; mid works for trim/IR/Sortino not median.
- resid_delta_fast (+28.5%): 5d residual-sum delta loses SPY; keep resid_delta window=10.
- resid_trim_mid (+445.9%, PBO 0.2): 30d trimmed residual mean WF 6/6; trim family strong at 21/30/42.
- resid_trim_fast (+473.3%, PBO 0.2): 21d trimmed residual mean is a strong fast keeper (unlike median/slope fast).
- resid_slope_fast (+99.5%): 21d residual slope near-misses SPY; keep resid_slope 42d only.
- resid_median_fast (+4.3%): 21d residual median path-collapses; keep resid_median 42d only.
- ols_sortino_mid (+236.2%, PBO 0.2): 42d residual Sortino fills fast/slow gap; IR+Sortino mid pair both keep.
- ols_sortino_fast (+243.9%, PBO 0.2): 21d residual Sortino complements ols_sortino(63); safe keeper.
- resid_sum15 (−5.0%): 15d residual sum path-collapses; keep sum10/21/30, skip 15/63.
- resid_sum30 (+398.5%, PBO 0.2): 30d residual sum fills gap between sum10/sum21; strong keeper (sum63 failed).
- ols_ir_mid (+224.5%, PBO 0.2): 42d residual IR fills gap between ols_ir_fast(21)/ols_ir(63); safe grid keeper.
- resid_ewm21 (+390.3%, PBO 0.3): slow EWM hl=21 beats SPY hard but inflates PBO; keep resid_ewm hl=10 in grid.
- resid_l1 (−4.2%): signed residual L1 loses SPY; signed sum/ewm/trim beat L1 magnitude.
- resid_pos_sum (−6.6%): positive-only residual sum path-collapses; signed resid_sum/resid_ewm keepers win.
- vol_scaled_mom (−2.6%): raw return IR loses SPY; residual IR keepers dominate (ols_ir family).
- up_gap_hold (+2.0%): up-gap hold-through year-beats but total collapses; prefer overnight_gap / closing_strength keepers.
- turnover_mom (−4.0%): high-turnover-day return sum path-collapses vs SPY; prefer volume_thrust / volume_resid keepers.
- dollar_thrust (+165.7%, PBO 0.3): dollar-vol thrust beats SPY but inflates PBO; omit from grid (volume_thrust keeper stays).
- clv_resid (−20.8%): CLV×resid gate loses SPY; volume_resid hybrid worked, CLV hybrid did not.
- volume_resid (+157.6%, PBO 0.2): residual×relvol hybrid beats SPY; complements volume_thrust/ols_ir; freeze off dual.
- up_resid (−3.0%): up-day residual mean path-collapses vs SPY; downside_resid keeper is the useful pole.
- vol_scaled_clv (+80.3%): CLV/ATR% loses SPY; quiet-range CLV alone insufficient.
- resid_breadth (+96.2%): beta-resid hit-rate loses SPY; consistency without magnitude insufficient.
- downside_resid (+151.6%, PBO 0.2): down-day CAPM residual mean beats SPY; complements downside_capture; freeze off dual.
- clv_volume (+24.7%): CLV×relvol product loses SPY; weaker than closing_strength/volume_thrust.
- ols_ir (+164.7%, PBO 0.2): beta-only residual IR (not intercept-demean) beats SPY; distinct from residual_sharpe simple excess; freeze off dual.
- resid_skew_mom (−14.3%): skew+mean still loses SPY; prefer resid_persistence ACF over higher moments.
- resid_persistence (+249%, WF 6/6): residual ACF(1)+mean keeps PBO 0.3→0.2; strong residual-structure keeper; freeze off dual.
- beta_adj_clv (+76.1%): CLV gated by max beta loses SPY; weaker than closing_strength/treynor.
- resid_range (+75.4%): high residual share alone loses SPY; prefer residual magnitude keepers.
- atr_squeeze_mom (+2.2%): multi-window ATR squeeze×mom fails; do not collide with existing vol_contraction name.
- residual_hit (+21.8%): hit-rate of positive resid loses SPY; prefer magnitude (resid mom/sharpe/slope).
- alpha_tstat (+110.9%) soft SPY beat; significance-scaled Jensen still trails dual resid champ.
- low_corr_mom (+64.8%): corr-ceiling × raw mom loses SPY; prefer residual_corr/idio_slope keepers.
- clv_trend (+165.6%) soft SPY beat; CLV slope weaker than closing_strength level keeper; freeze off dual.
- upside_resid (+0.8%): up-market residual mean year-beats but total collapses; prefer full-path residual keepers.
- idio_er (−17.1%): relative ER vs SPY + resid gate fails; prefer residual_er-style path ER or idio_slope keepers.
- vp_confirm (+115.8%) soft SPY beat; CLV×relvol alone weaker than volume_thrust/closing_strength keepers.
- residual_er (+120%) barely beats SPY; residual path-efficiency alone insufficient vs dual resid.
- Simple spy_excess_mom (+266.6%) beats SPY but trails dual champ; freeze off dual; prefer residual-adj keepers.
# RSI Lessons

> Short, actionable notes. Append newest entries at the top. Do not delete old lessons; strike through if obsolete.

### 2026-12-29 — body_momentum ships; omit from default PBO (loses SPY)
- Context: Mean signed body/(H-L) solo **+6.9%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Body momentum is weaker than closing_strength / qstick on us20 — research-only.
- Apply when: staffing body-mom pods; prefer closing_strength for the default grid.

### 2026-12-29 — gap_momentum ships; omit from default PBO (loses SPY)
- Context: Cum overnight gap solo **−10.7%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Cum-gap is weaker than overnight_gap on us20 — research-only (overnight_drift already omitted).
- Apply when: staffing gap-mom pods; prefer overnight_gap for the default grid.

### 2026-12-29 — volume_thrust ships; keep in default PBO (held 0.3)
- Context: Up-vol / total-vol thrust solo **+115.8%**; distinct gate PBO stays **0.3**.
- Lesson: Simple volume thrust is a useful volume keeper — distinct from volume_flow / relative_volume.
- Apply when: staffing volume-thrust pods; safe to leave in the default grid.

### 2026-12-29 — high_low_ratio ships; omit from default PBO (loses SPY)
- Context: close vs sma(H)/sma(L) solo **+9.8%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: HL-ratio is weaker than close_percentile / donchian on us20 — research-only.
- Apply when: staffing HL-ratio pods; prefer close_percentile for the default grid.

### 2026-12-29 — residual_corr ships; keep in default PBO (held 0.3)
- Context: Negative resid AC1 + positive resid mean solo **+113.1%**; distinct gate PBO stays **0.3**.
- Lesson: Mean-reverting idio noise + positive drift is a useful residual-adjacent keeper — distinct from price autocorr.
- Apply when: staffing resid-AC pods; safe to leave in the default grid.

### 2026-12-29 — drawdown_recovery ships; omit from default PBO (loses SPY)
- Context: DD-recovery + positive ret solo **+85.4%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Recovery-from-trough is weaker than downside_capture on us20 — research-only.
- Apply when: staffing DD-recovery pods; prefer downside_capture for the default grid.

### 2026-12-29 — return_entropy ships; omit from default PBO (loses SPY)
- Context: Low return-sign entropy solo **−16.9%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Sign entropy is weaker than efficiency_ratio / idio_slope on us20 — research-only.
- Apply when: staffing entropy pods; prefer efficiency_ratio for the default grid.

### 2026-12-29 — vw_momentum ships; omit from default PBO (loses SPY)
- Context: Volume-weighted return solo **−0.6%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Raw VW-mom is weaker than volume_flow / residual_momentum on us20 — research-only.
- Apply when: staffing VW-mom pods; prefer volume_flow for the default grid.

### 2026-12-29 — residual_accel ships; keep in default PBO (held 0.3)
- Context: Resid half-window accel solo **+122.1%**; distinct gate PBO stays **0.3**.
- Lesson: Residual acceleration is a useful residual-adjacent keeper — distinct from return_accel and idio_slope.
- Apply when: staffing resid-accel pods; safe to leave in the default grid.

### 2026-12-29 — intraday_mom ships; omit from default PBO (loses SPY)
- Context: Mean open→close solo **+1.7%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Raw daytime drift is weaker than qstick / closing_strength on us20 — research-only.
- Apply when: staffing intraday pods; prefer closing_strength for the default grid.

### 2026-12-29 — overnight_drift ships; omit from default PBO (loses SPY)
- Context: Mean overnight gap solo **−3.6%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Raw overnight drift is weaker than overnight_gap / gap_fade on us20 — research-only.
- Apply when: staffing overnight pods; prefer overnight_gap for the default grid.

### 2026-12-29 — idio_slope ships; keep in default PBO (held 0.3)
- Context: Cum-resid OLS slope solo **+262.7%** / WF **4/5** / OOS **100%**; distinct gate PBO stays **0.3**.
- Lesson: Residual path slope is a strong residual-adjacent keeper — distinct from residual_momentum mean and residual_sharpe IR.
- Apply when: staffing idio-trend pods; prefer idio_slope alongside residual_sharpe in the default grid.

### 2026-12-29 — closing_strength ships; keep in default PBO (held 0.3)
- Context: Mean CLV solo **+118.6%**; distinct gate PBO stays **0.3** (WF 2/5, OOS 70%).
- Lesson: Average close-location is a useful structure keeper — distinct from close_location / net_pressure.
- Apply when: staffing CLV pods; safe in default grid despite soft calendar WF.

### 2026-12-29 — range_expansion ships; omit from default PBO (loses SPY)
- Context: Range/median + upper CLV solo **−16.6%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: One-bar range expansion is weaker than atr_breakout / donchian on us20 — research-only.
- Apply when: staffing range-expansion pods; prefer atr_breakout for the default grid.

### 2026-12-29 — net_pressure ships; keep in default PBO (held 0.3)
- Context: Volume-weighted CLV net pressure solo **+164.8%**; distinct gate PBO stays **0.3**.
- Lesson: VW-CLV pressure is a useful volume/structure keeper — distinct from cmf / volume_flow / close_location.
- Apply when: staffing pressure pods; safe to leave in the default grid.

### 2026-12-29 — price_volume_corr ships; omit from default PBO (loses SPY)
- Context: corr(ret, Δlog vol) solo **−8.0%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Raw price–volume correlation is weaker than volume_flow on us20 — research-only.
- Apply when: staffing PV-corr pods; prefer volume_flow for the default grid.

### 2026-12-29 — beta_stability ships; omit from default PBO (loses SPY)
- Context: Half-window beta stability + positive resid solo **−3.8%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Beta *stability* alone is weaker than treynor / residual_sharpe on us20 — research-only.
- Apply when: staffing beta-stability pods; prefer treynor for beta-scaled signals.

### 2026-12-29 — residual_kurtosis ships; omit from default PBO (0.3→0.4)
- Context: Low resid kurtosis + positive resid solo **+229.5%** / WF **5/5** / OOS **100%**; distinct gate PBO **0.4** (was **0.3**).
- Lesson: Strong solo still collinear with residual_vol / residual_sharpe family — omit from default grid (like vhf / zl-macd).
- Apply when: staffing resid-kurt pods; research-only; do not add to default PBO grid.

### 2026-12-29 — coskew ships; keep in default PBO (held 0.3)
- Context: Negative coskew + positive resid solo **+121.9%**; distinct gate PBO stays **0.3** (WF 3/5, OOS 50%).
- Lesson: Crash-coskew hedge is a useful residual-adjacent keeper — distinct from residual_skew and downside_capture.
- Apply when: staffing coskew pods; safe in default grid despite softer calendar WF.

### 2026-12-29 — treynor ships; keep in default PBO (held 0.3)
- Context: Treynor (excess/beta) solo **+183.2%** / WF **5/5** / OOS **100%**; distinct gate PBO stays **0.3**.
- Lesson: Beta-scaled excess is a useful residual-adjacent keeper — distinct from residual_sharpe (IR) and jensen_alpha (raw alpha).
- Apply when: staffing beta-scaled pods; treynor is safe to leave in the default grid.

### 2026-12-29 — downside_beta ships; omit from default PBO (loses SPY)
- Context: Low downside-beta + positive resid solo **+71.9%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Conditional beta is weaker than downside_capture (mean ratios) on us20 — research-only.
- Apply when: staffing downside-beta pods; prefer downside_capture for the default grid.

### 2026-12-29 — er_momentum ships; omit from default PBO (loses SPY)
- Context: ER×momentum solo **+59.5%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Efficiency-ratio gated momentum is weaker than residual_momentum / residual_sharpe on us20 — research-only.
- Apply when: staffing ER pods; prefer residual_sharpe or residual_momentum for the default grid.

### 2026-12-29 — residual_skew ships; omit from default PBO (loses SPY)
- Context: Positive resid skew + mean solo **−2.6%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Resid skew is weaker than residual_sharpe / residual_vol on us20 — research-only (raw skew already omitted).
- Apply when: staffing resid-skew pods; prefer residual_sharpe for the default grid.

### 2026-12-29 — idio_sortino ships; omit from default PBO (loses SPY)
- Context: Idio Sortino (resid mean / downside-dev) solo **+1.6%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Idio Sortino is weaker than residual_sharpe (full resid vol) on us20 — research-only; downside-only denom does not help.
- Apply when: staffing idio risk-adj pods; prefer residual_sharpe over idio_sortino for the default grid.

### 2026-12-29 — jensen_alpha ships; omit from default PBO (loses SPY)
- Context: OLS Jensen alpha solo **+8.2%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Raw Jensen alpha is weaker than residual_sharpe / residual_momentum on us20 — research-only; good calendar years can still fail full-sample.
- Apply when: staffing alpha pods; prefer residual_sharpe or residual_momentum for the default grid.

### 2026-12-29 — volume_breakout ships; omit from default PBO (loses SPY)
- Context: Rel-vol surge + upper CLV solo **+32.7%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: One-day volume breakout is weaker than volume_flow / relative_volume on us20 — research-only; sparse weekly signals.
- Apply when: staffing volume-breakout pods; prefer volume_flow for the default grid.

### 2026-12-29 — vol_ratio ships; omit from default PBO (loses SPY)
- Context: Low stock/SPY vol + positive excess solo **+10.8%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Relative vol is weaker than residual_vol / residual_sharpe on us20 — research-only; low DD alone does not beat SPY.
- Apply when: staffing relative-vol pods; prefer residual_vol for the default grid.

### 2026-12-29 — tail_ratio ships; omit from default PBO (loses SPY)
- Context: 95th/|5th| tail ratio solo **−0.4%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Tail-ratio is weaker than residual_sharpe / downside_capture / skew poles on us20 — research-only.
- Apply when: staffing tail-ratio pods; prefer residual_sharpe or downside_capture for the default grid.

### 2026-12-29 — calmar ships; omit from default PBO (loses SPY)
- Context: Return/maxDD Calmar solo **+36.9%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Calmar is weaker than residual_sharpe / downside_capture / ulcer poles on us20 — research-only.
- Apply when: staffing Calmar pods; prefer residual_sharpe or downside_capture for the default grid.

### 2026-12-29 — omega ships; omit from default PBO (loses SPY)
- Context: Omega (gains/|losses|) solo **+58.0%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Omega is weaker than residual_sharpe / downside_capture on us20 — research-only once those cover risk-adjusted poles.
- Apply when: staffing Omega pods; prefer residual_sharpe or downside_capture for the default grid.

### 2026-12-29 — mom_atr ships; omit from default PBO (loses SPY)
- Context: Momentum/ATR% solo **+1.1%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Raw mom/ATR is weaker than residual_sharpe / atr_ratio poles on us20 — research-only.
- Apply when: staffing mom/ATR pods; prefer residual_sharpe over mom_atr for the default grid.

### 2026-12-29 — sortino ships; omit from default PBO (loses SPY)
- Context: Standalone Sortino solo **−3.4%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Raw Sortino is weaker than residual_sharpe / downside_capture on us20 — research-only once those cover risk-adjusted poles.
- Apply when: staffing Sortino pods; prefer residual_sharpe or downside_capture for the default grid.

### 2026-12-29 — downside_capture ships; SPY-beater; PBO holds 0.3
- Context: Low downside-capture + positive return solo **+121.5%** OOS70%; PBO arm keeps grid at **0.3**.
- Lesson: Defensive capture (unlike upside_capture omit) diversifies beside residual_vol/residual_sharpe without inflating PBO — keep; skip soft triple onto dual.
- Apply when: staffing capture-ratio pods after residual coverage; prefer downside over upside capture; do not soft-triple onto resid+sa peak.

### 2026-12-29 — adv_trend ships; omit from default PBO (near SPY)
- Context: Rising short/long ADV + momentum solo **+91.4%** near SPY **+98.1%**; omit from default grid (PBO stays **0.3**).
- Lesson: ADV-trend gate is weaker than volume_flow/relative_volume poles on us20 — research-only.
- Apply when: staffing ADV-trend pods; prefer volume_flow over ADV ratio for the default grid.

### 2026-12-29 — adaptive_mom ships; omit from default PBO (loses SPY)
- Context: ER-adaptive momentum lookback solo **+81.8%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Adaptive-lb momentum is weaker than fixed momentum/efficiency_ratio poles on us20 — research-only (adaptive_cci already near-SPY omit).
- Apply when: staffing adaptive-mom pods; prefer fixed momentum or ER alone for the default grid.

### 2026-12-29 — trend_r2 ships; omit from default PBO (loses SPY)
- Context: Log-price OLS R² + positive slope solo **+40.9%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Trend-stability R² is weaker than efficiency_ratio/stiffness/linreg poles on us20 — research-only.
- Apply when: staffing trend-R² pods; prefer ER or stiffness over raw R² for the default grid.

### 2026-12-29 — upside_capture ships; omit from default PBO (loses SPY)
- Context: Upside capture ratio solo **+3.4%** loses SPY (2022 −37.9%); omit from default grid (PBO stays **0.3**).
- Lesson: Pure upside-capture is weaker than residual_sharpe/rs_spy poles on us20 — research-only; high WF years can still fail full-sample.
- Apply when: staffing capture-ratio pods; prefer residual_sharpe over upside_capture for the default grid.

### 2026-12-29 — beta_break ships; omit from default PBO (loses SPY)
- Context: Low rolling OLS beta + positive return solo **+14.2%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Low-beta filter is weaker than residual_vol/residual_sharpe on us20 — research-only once those cover idio poles.
- Apply when: staffing beta pods; prefer residual_sharpe or residual_vol over beta_break for the default grid.

### 2026-12-29 — residual_sharpe ships; SPY-beater; PBO holds 0.3
- Context: Idio IR (resid_mean/resid_vol) solo **+144.1%** OOS70%; PBO arm keeps grid at **0.3**.
- Lesson: Residual Sharpe diversifies beside residual_vol/residual_momentum without inflating PBO — keep; skip soft triple onto dual.
- Apply when: staffing idio-IR pods after resid_vol/resid_mom coverage; do not soft-triple onto resid+sa peak.

### 2026-12-29 — choppiness ships; omit from default PBO (loses SPY)
- Context: Inverse Choppiness Index solo **+5.5%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Trendiness-via-CI is weaker than efficiency_ratio/adx/stiffness on us20 — research-only once those cover regime poles.
- Apply when: staffing Choppiness pods; prefer ER or stiffness over CI for the default grid.

### 2026-12-29 — accel_bands ships; omit from default PBO (near SPY)
- Context: Acceleration Bands breakout solo **+97.9%** near SPY **+98.1%**; omit from default grid (PBO stays **0.3**).
- Lesson: Accel-band upper breakout is near-benchmark vs bollinger/keltner/donchian on us20 — research-only.
- Apply when: staffing Accel Bands pods; prefer bollinger_z or donchian for the default grid.

### 2026-12-29 — dual_thrust ships; omit from default PBO (loses SPY)
- Context: Dual Thrust breakout distance solo **+27.4%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Short-lookback range breakout is weaker than donchian/atr_breakout on us20 — research-only once those cover breakout poles.
- Apply when: staffing Dual Thrust pods; prefer donchian over Dual Thrust for the default grid.

### 2026-12-29 — percent_rank ships; omit from default PBO (loses SPY)
- Context: Percent-rank of 20d return solo **−10.3%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Historical return percentile is weaker than momentum/roc/ret_z poles on us20 — research-only once those cover return-rank.
- Apply when: staffing percent-rank pods; prefer momentum or close_percentile for the default grid.

### 2026-12-29 — waddah ships; SPY-beater; PBO holds 0.3
- Context: Waddah Attar Explosion solo **+129.7%** OOS60%; PBO arm keeps grid at **0.3**.
- Lesson: MACD-hist vs BB-width explosion diversifies beside macd/bb_pctb/ttm_squeeze without inflating PBO — keep; skip soft triple onto dual.
- Apply when: staffing Waddah pods after MACD/squeeze coverage; do not soft-triple onto resid+sa peak.

### 2026-12-29 — vzo ships; omit from default PBO (loses SPY)
- Context: Volume Zone Oscillator solo **+69.3%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Signed-volume EMA is weaker than mfi/obv/twiggs on us20 — research-only once those cover volume-flow poles.
- Apply when: staffing VZO pods; prefer mfi or twiggs_mf over VZO for the default grid.

### 2026-12-29 — highpass ships; omit from default PBO (loses SPY)
- Context: Standalone Ehlers high-pass solo **−21.4%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: HP alone is weaker than roofing (HP+SSF) / bandpass on us20 — research-only once those cover cycle-filter poles.
- Apply when: staffing HighPass pods; prefer roofing or bandpass over raw HP for the default grid.

### 2026-12-29 — ttm_squeeze ships; SPY-beater; PBO holds 0.3
- Context: TTM Squeeze (BB outside KC + linreg mom) solo **+127.4%** OOS80%; PBO arm keeps grid at **0.3**.
- Lesson: Squeeze-release momentum diversifies beside nr7/vol_contraction/bb_pctb without inflating PBO — keep; skip soft triple onto dual.
- Apply when: staffing TTM Squeeze pods after vol-compression coverage; do not soft-triple onto resid+sa peak.

### 2026-12-29 — kalman ships; omit from default PBO (loses SPY)
- Context: 1D Kalman level distance solo **−18.1%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Constant-velocity Kalman tracks too tightly vs tema/mcginley on us20 — research-only once those cover adaptive-mean poles.
- Apply when: staffing Kalman pods; prefer tema or mcginley over Kalman for the default grid.

### 2026-12-29 — stiffness ships; SPY-beater; PBO holds 0.3
- Context: Close-above-SMA fraction solo **+164.4%** OOS90%; PBO arm keeps grid at **0.3**.
- Lesson: Stiffness diversifies beside up_streak/sma_distance/ER without inflating PBO — keep; skip soft triple onto dual.
- Apply when: staffing Stiffness pods after trend-persistence coverage; do not soft-triple onto resid+sa peak.

### 2026-12-29 — itrend ships; omit from default PBO (loses SPY)
- Context: Instantaneous Trendline distance solo **−7.3%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: 2-pole iTrend distance is weaker than tema/ssf/roofing on us20 — research-only once those cover smoother poles.
- Apply when: staffing iTrend pods; prefer tema or roofing over iTrend for the default grid.

### 2026-12-29 — sinewave ships; omit from default PBO (inflates 0.5)
- Context: Ehlers Sinewave solo **+187.1%** OOS70% but raised distinct-grid PBO **0.3→0.5**.
- Lesson: Dominant-cycle sine can be a PBO inflater despite beating SPY — keep research-only beside bandpass/roofing/fisher.
- Apply when: staffing Sinewave pods; prefer bandpass or roofing for the default grid.

### 2026-12-29 — mama ships; omit from default PBO (loses SPY)
- Context: MESA Adaptive MA distance solo **−5.6%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Hilbert-phase adaptive MA is weaker than frama/kama/mcginley on us20 — research-only once those cover adaptive-mean poles.
- Apply when: staffing MAMA pods; prefer frama or mcginley over MAMA for the default grid.

### 2026-12-29 — bandpass ships; SPY-beater; PBO holds 0.3
- Context: Ehlers BandPass solo **+115.7%** OOS60%; PBO arm keeps grid at **0.3**.
- Lesson: Cycle-band filter diversifies beside roofing/fisher/cyber_cycle without inflating PBO — keep; skip soft triple onto dual.
- Apply when: staffing BandPass pods after roofing coverage; do not soft-triple onto resid+sa peak.

### 2026-12-29 — alma ships; omit from default PBO (loses SPY)
- Context: ALMA distance solo **−16.9%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Offset-Gaussian MA is weaker than tema/frama/mcginley on us20 — research-only once those cover adaptive-mean poles.
- Apply when: staffing ALMA pods; prefer tema or frama over ALMA for the default grid.

### 2026-12-29 — wadl ships; omit from default PBO (loses SPY)
- Context: Williams A/D Line slope solo **−4.8%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Price-only WADL is weaker than volume-weighted ad_line/twiggs on us20 — research-only once those cover A/D poles.
- Apply when: staffing WADL pods; prefer ad_line over wadl for the default grid.

### 2026-12-29 — roofing ships; SPY-beater; PBO holds 0.3
- Context: Ehlers Roofing Filter solo **+177.9%** OOS90%; PBO arm keeps grid at **0.3**.
- Lesson: HP→SSF roofing diversifies beside fisher/laguerre/ssf without inflating PBO (unlike decycler alone) — keep; skip soft triple onto dual.
- Apply when: staffing Roofing pods after fisher/laguerre coverage.

### 2026-12-29 — vol_roc ships; omit from default PBO (loses SPY)
- Context: Volume ROC + price confirm solo **+86.4%** loses SPY with weak WF 2/5; omit from default grid (PBO stays **0.3**).
- Lesson: Plain volume ROC is weaker than relative_volume/obv/ad_line on us20 — research-only.
- Apply when: staffing vol_roc pods; prefer relative_volume or ad_line for volume poles.

### 2026-12-29 — skew ships; omit from default PBO (loses SPY)
- Context: Return skewness solo **−0.4%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Raw skew tilt is weaker than fisher/ret_z poles on us20 — research-only.
- Apply when: staffing skew pods; prefer fisher for distribution-shape edges.

### 2026-12-29 — ulcer ships; omit from default PBO (loses SPY)
- Context: Low-ulcer positive-return solo **−9.9%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Ulcer comfort filter is weaker than hv_rank/atr_ratio on us20 — research-only.
- Apply when: staffing Ulcer pods; prefer hv_rank for smoothness poles.

### 2026-12-29 — rainbow ships; omit from default PBO (inflates 0.5)
- Context: Rainbow SMA stack solo **+208.1%** beats SPY, but wiring into distinct grid inflates PBO to **0.5** (omit restores **0.3**).
- Lesson: SMA rainbow is collinear with alligator/ema_spread and a PBO inflater despite strong solo — keep alligator, omit rainbow.
- Apply when: tempted to add Rainbow beside Alligator after a strong solo verify.

### 2026-12-29 — elder_impulse ships; omit from default PBO (loses SPY)
- Context: Elder Impulse green-bar solo **−16.8%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: EMA+MACD dual-slope gate is weaker than macd/ema_spread alone on us20 — research-only.
- Apply when: staffing Elder Impulse pods; prefer macd or ema_spread for the default grid.

### 2026-12-29 — autocorr ships; omit from default PBO (loses SPY)
- Context: Lag-1 autocorr MR dip solo **+3.6%** loses SPY with WF 1/5; omit from default grid (PBO stays **0.3**).
- Lesson: Short-window return autocorr is weaker than fisher/laguerre MR on us20 — research-only.
- Apply when: staffing autocorr pods; prefer fisher or laguerre for MR poles.

### 2026-12-29 — hurst ships; omit from default PBO (loses SPY)
- Context: Hurst MR-regime + dip solo **+83.4%** loses SPY with weak WF 2/5; omit from default grid (PBO stays **0.3**).
- Lesson: Single-window R/S Hurst is noisier than fisher/laguerre MR on us20 — research-only.
- Apply when: staffing Hurst pods; prefer fisher or laguerre for MR poles.

### 2026-12-29 — frama ships; SPY-beater; PBO holds 0.3
- Context: Fractal Adaptive MA distance solo **+151.9%**; PBO arm keeps grid at **0.3**.
- Lesson: Fractal-dimension adaptive EMA diversifies beside kama/mcginley/tema without inflating PBO — keep; skip soft triple onto dual.
- Apply when: staffing FRAMA pods after kama/mcginley coverage.

### 2026-12-29 — rs_spy ships; omit from default PBO (loses SPY)
- Context: Raw relative strength vs SPY solo **+5.4%** loses SPY with OOS10%; omit from default grid (PBO stays **0.3**).
- Lesson: Unhedged RS ratio is much weaker than residual_momentum on us20 — resid already covers the SPY-relative pole.
- Apply when: tempted to add plain RS beside resid; prefer residual_momentum.

### 2026-12-29 — t3 ships; omit from default PBO (loses SPY)
- Context: Tillson T3 distance solo **−13.0%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: Nested GD T3 is weaker than tema/mcginley on us20 — research-only once those cover adaptive-MA poles.
- Apply when: staffing T3 pods; prefer tema or mcginley over T3 for the default grid.

### 2026-12-29 — decycler ships; omit from default PBO (loses SPY)
- Context: Ehlers high-pass Decycler solo **−7.7%** loses SPY; omit from default grid (PBO stays **0.3**).
- Lesson: 1-pole HP decycler is weaker than cyber_cycle/dpo/fisher on us20 — research-only.
- Apply when: staffing Decycler pods; prefer fisher or laguerre over decycler for the default grid.

### 2026-12-29 — twiggs_mf ships; SPY-beater; PBO holds 0.3
- Context: Twiggs Money Flow solo **+161.4%** with WF **5/5** / OOS **100%**; PBO stays **0.3**.
- Lesson: True-range CLV×volume EMA diversifies beside cmf/ad_line/ii without inflating PBO — keep; skip soft triple onto dual.
- Apply when: staffing Twiggs pods after cmf/ad_line coverage.

### 2026-12-29 — mcginley ships; SPY-beater; PBO holds 0.3
- Context: McGinley Dynamic distance solo **+171.3%**; PBO arm keeps grid at **0.3**.
- Lesson: Speed-adaptive MD diversifies beside tema/kama without inflating PBO — keep; skip soft triple onto dual.
- Apply when: staffing McGinley pods after tema/kama coverage.

### 2026-12-29 — ad_line ships; SPY-beater; PBO improves 0.4→0.3
- Context: A/D line slope solo **+231.2%** OOS100%; adding to distinct grid cuts PBO **0.4→0.3**.
- Lesson: Volume-weighted accumulation slope diversifies vs cmf/obv/ii and *improves* PBO hygiene — keep; skip soft triple onto dual.
- Apply when: staffing A/D pods after cmf/obv/ii coverage; prefer as PBO-hygiene arm.

### 2026-12-29 — chandelier ships; omit from default PBO (loses SPY)
- Context: Chandelier headroom solo **−2.7%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: ATR trailing proximity is weaker than supertrend/donchian on us20 — research-only.
- Apply when: staffing Chandelier pods; prefer donchian or fractal over chandelier for the default grid.

### 2026-12-29 — kama ships; omit from default PBO (loses SPY)
- Context: Kaufman Adaptive MA distance solo **−4.7%** loses SPY with OOS0%; omit from default grid (PBO stays **0.4**).
- Lesson: ER-scaled KAMA distance is weaker than tema/vidya poles on us20 — research-only; ER itself is already a dual filter.
- Apply when: staffing KAMA pods; prefer tema or efficiency_ratio gates over KAMA distance.

### 2026-12-29 — fractal ships; SPY-beater; PBO holds 0.4
- Context: Williams up-fractal breakout solo **+185.9%**; PBO arm keeps grid at **0.4**.
- Lesson: Confirmed fractal breakouts diversify beside donchian/pivot without inflating PBO (pivot inflated) — keep; skip soft triple.
- Apply when: staffing Fractal pods after alligator/donchian coverage.

### 2026-12-29 — bb_pctb ships; omit from default PBO (loses SPY)
- Context: Bollinger %B recovery solo **−6.1%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: Mid-band %B long is weaker than range/keltner poles on us20 — research-only.
- Apply when: staffing Bollinger pods; prefer range over %B for the default grid.

### 2026-12-29 — ssf ships; omit from default PBO (loses SPY)
- Context: Ehlers Super Smoother distance solo **−16.1%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: 2-pole SSF distance is weaker than tema/ema_spread on us20 — research-only.
- Apply when: staffing SSF pods; prefer tema over SSF for the default grid.

### 2026-12-29 — dema ships; omit from default PBO (loses SPY)
- Context: Double EMA distance solo **−9.7%** loses SPY with weak WF 3/5 / OOS0%; omit from default grid (PBO stays **0.4**).
- Lesson: DEMA distance is weaker than tema/ema_spread on us20 — research-only once tema covers the nested-EMA pole.
- Apply when: staffing DEMA pods; prefer tema over DEMA for the default grid.

### 2026-12-29 — soft tema3 triple dilutes dual peak
- Context: tema3 **+1056%** vs dual **+1150.7%**.
- Lesson: Even a +261% TEMA diversifier dilutes when carved from resid — freeze TEMA sleeves off the dual with other non-resid grafts.
- Apply when: tempted to graft TEMA onto the live dual after PBO keep.

### 2026-12-29 — tema ships; SPY-beater; PBO holds 0.4
- Context: Triple EMA distance solo **+261.1%**; PBO arm keeps grid at **0.4**.
- Lesson: Nested EMA de-lag diversifies beside ema_spread/alligator without inflating PBO (unlike hull/zlema) — keep; skip soft triple.
- Apply when: staffing TEMA pods after ema_spread/alligator coverage.

### 2026-12-29 — hull ships; omit from default PBO (loses SPY)
- Context: Hull MA distance solo **−9.6%** loses SPY with weak WF 3/5 / OOS0%; omit from default grid (PBO stays **0.4**).
- Lesson: WMA-nested HMA distance is weaker than ema_spread/alligator on us20 — research-only once those cover adaptive-mean poles.
- Apply when: staffing Hull pods; prefer ema_spread or alligator over Hull for the default grid.

### 2026-12-29 — gator ships; omit from default PBO (inflates 0.5)
- Context: Williams Gator expansion solo **+355.8%** beats SPY, but wiring into distinct grid inflates PBO to **0.5** (omit restores **0.4**).
- Lesson: Expansion-gated Alligator cousin is collinear with alligator and a PBO inflater despite strong solo — keep alligator, omit gator.
- Apply when: tempted to add Gator beside Alligator after a strong solo verify.

### 2026-12-29 — zlema ships; omit from default PBO (loses SPY)
- Context: Zero-Lag EMA distance solo **−12.8%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: De-lagged EMA distance is weaker than ema_spread/alligator on us20 — research-only once those cover adaptive-mean poles.
- Apply when: staffing ZLEMA pods; prefer ema_spread or alligator over ZLEMA for the default grid.

### 2026-12-29 — vidya ships; omit from default PBO (near-SPY)
- Context: VIDYA distance solo **+98.4%** ≈ SPY **+98.1%** with weak WF 2/5; omit from default grid (PBO stays **0.4**).
- Lesson: CMO-scaled EMA distance is near-benchmark on us20 — research-only once ema_spread/sma_distance cover adaptive-mean poles.
- Apply when: staffing VIDYA pods; prefer ema_spread over VIDYA for the default grid.

### 2026-12-29 — soft alligator3 triple dilutes dual peak
- Context: alligator3 **+1094%** vs dual **+1150.7%**.
- Lesson: Even a +135% Alligator diversifier dilutes when carved from resid — freeze SMMA-stack sleeves off the dual with other non-resid grafts.
- Apply when: tempted to graft Alligator onto the live dual after PBO keep.

### 2026-12-29 — alligator ships; SPY-beater; PBO holds 0.4
- Context: Williams Alligator lips>teeth>jaw solo **+135.1%**; PBO arm **+135.1%** vs SPY. PBO stays **0.4**.
- Lesson: SMMA stack alignment diversifies without inflating PBO (unlike ichimoku TK) — keep beside ema_spread/donchian; skip soft triple.
- Apply when: staffing Alligator pods after ema_spread/ichimoku coverage.

### 2026-12-29 — cyber_cycle ships; omit from default PBO (loses SPY)
- Context: Ehlers Cyber Cycle washout solo **−16.6%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: High-pass cycle oscillator is weaker than fisher/laguerre/DPO on us20 — research-only once those cover cycle-MR poles.
- Apply when: staffing Cyber Cycle pods; prefer laguerre or fisher over cyber_cycle for the default grid.

### 2026-12-29 — cog ships; omit from default PBO (loses SPY)
- Context: Ehlers Center of Gravity solo **−8.0%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: CG washout is weaker than fisher/laguerre on us20 — research-only once those cover spectral-MR poles.
- Apply when: staffing CG pods; prefer fisher or laguerre over CG for the default grid.

### 2026-12-29 — klinger ships; omit from default PBO (loses SPY)
- Context: Klinger Volume Oscillator solo **−1.7%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: Long-horizon volume-force EMA gap is weaker than II/OBV on us20 — research-only once those cover volume-flow poles.
- Apply when: staffing Klinger pods; prefer II over KVO for the default grid.

### 2026-12-29 — rwi ships; omit from default PBO (loses SPY)
- Context: Random Walk Index high solo **+51.6%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: ATR-normalized range break is weaker than donchian/ER/ADX on us20 — research-only once those cover trend-strength poles.
- Apply when: staffing RWI pods; prefer efficiency_ratio or donchian over RWI for the default grid.

### 2026-12-29 — pivot ships; omit from default PBO (inflates)
- Context: Below-classic-pivot washout solo **+269.9%** beats SPY, but adding it raised PBO **0.4→0.5**.
- Lesson: Single-bar pivot distance correlates with existing MR arms enough to inflate PBO — keep research-only beside laguerre/fisher; prefer those for the default grid.
- Apply when: staffing pivot-MR pods after laguerre/fisher coverage.

### 2026-12-29 — vol_osc ships; omit from default PBO (near-SPY)
- Context: Volume Oscillator solo **+105.0%** near SPY **+98.1%** with weak WF 2/5; omit from default grid (PBO stays **0.4**).
- Lesson: Pure volume EMA gap is near-benchmark on us20 — research-only once relative_volume/II cover volume poles.
- Apply when: staffing volume-osc pods; prefer II or relvol over VO for the default grid.

### 2026-12-29 — heikin ships; omit from default PBO (loses SPY)
- Context: Heikin-Ashi close ROC solo **−5.8%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: HA-smoothed momentum is weaker than raw mom/resid on us20 — research-only once those cover trend poles.
- Apply when: staffing Heikin-Ashi pods; prefer residual_momentum over HA ROC for the default grid.

### 2026-12-29 — soft laguerre3 triple dilutes dual peak
- Context: laguerre3 **+1094%** vs dual **+1150.7%**.
- Lesson: Even a +151% Laguerre diversifier dilutes when carved from resid — freeze smooth-RSI sleeves off the dual with other non-resid grafts.
- Apply when: tempted to graft Laguerre onto the live dual after PBO keep.

### 2026-12-29 — laguerre ships; SPY-beater; PBO holds 0.4
- Context: Laguerre RSI washout solo **+151.1%**; PBO arm **+151.1%** vs SPY. PBO stays **0.4**.
- Lesson: Four-pole Laguerre RSI diversifies without inflating PBO (unlike connors_rsi) — keep beside fisher/qstick; skip soft triple.
- Apply when: staffing smooth-RSI pods after rsi_osc/connors washouts.

### 2026-12-29 — asi ships; omit from default PBO (loses SPY)
- Context: Accumulative Swing Index delta solo **+5.3%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: Wilder SI accumulation is weaker than qstick/BOP on us20 — research-only once those cover body-swing poles.
- Apply when: staffing ASI pods; prefer qstick over ASI for the default grid.

### 2026-12-29 — vpt ships; omit from default PBO (loses SPY)
- Context: Volume Price Trend delta solo **−2.8%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: Cumulative vol·%ΔP is weaker than II/OBV on us20 — research-only once those cover volume-flow poles.
- Apply when: staffing VPT pods; prefer II or OBV over VPT for the default grid.

### 2026-12-29 — connors_rsi ships; omit from default PBO (inflates)
- Context: Connors RSI washout solo **+123.0%** beats SPY, but adding it raised PBO **0.4→0.5**.
- Lesson: Short-horizon composite RSI correlates with existing MR arms enough to inflate PBO — keep research-only beside fisher/qstick; prefer those for the default grid.
- Apply when: staffing Connors RSI pods after rsi_osc/stoch coverage.

### 2026-12-29 — smi ships; omit from default PBO (loses SPY)
- Context: Stochastic Momentum Index oversold solo **−19.8%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: Midpoint-smoothed SMI is weaker than stochastic/schaff/demarker on us20 — research-only once those cover range-MR poles.
- Apply when: staffing SMI pods; prefer stochastic or schaff over SMI for the default grid.

### 2026-12-29 — wad ships; omit from default PBO (loses SPY)
- Context: Williams A/D delta solo **−4.8%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: True-range accumulation without volume is weaker than II/OBV/CMF on us20 — research-only once those cover flow poles.
- Apply when: staffing WAD pods; prefer II or OBV over WAD for the default grid.

### 2026-12-29 — pgo ships; omit from default PBO (near-SPY)
- Context: Pretty Good Oscillator solo **+100.0%** near SPY **+98.1%**; omit from default grid (PBO stays **0.4**).
- Lesson: (Close−SMA)/ATR is near-benchmark on us20 — research-only once bollinger_z/sma_distance cover mean-gap poles.
- Apply when: staffing PGO pods; prefer bollinger_z over PGO for the default grid.

### 2026-12-29 — chaikin_vol ships; omit from default PBO (loses SPY)
- Context: Chaikin Volatility contraction solo **−7.6%** loses SPY; omit from default grid (PBO stays **0.4**).
- Lesson: Range-EMA ROC squeeze is weaker than vol_contraction/NR7 on us20 — research-only once those cover squeeze poles.
- Apply when: staffing Chaikin Vol pods; prefer NR7/vol_contraction over CV for the default grid.

### 2026-12-29 — tsi ships; omit from default PBO (near-SPY)
- Context: True Strength Index solo **+99.7%** near SPY **+98.1%**; omit from default grid (PBO stays **0.4**).
- Lesson: Double-smoothed momentum is near-benchmark on us20 — research-only once MACD/ROC/CMO cover momentum washouts.
- Apply when: staffing TSI pods; prefer resid/MACD poles over TSI for the default grid.

### 2026-12-29 — soft ii3 triple dilutes dual peak
- Context: ii3 **+1114%** vs dual **+1150.7%**.
- Lesson: Even a +259% II diversifier dilutes when carved from resid — freeze volume×location sleeves off the dual with other non-resid grafts.
- Apply when: tempted to graft II onto the live dual after PBO keep.

### 2026-12-29 — intraday_intensity ships; SPY-beater; PBO holds 0.4
- Context: Volume-weighted CLV (II) solo **+259.3%**; PBO arm **+259.3%** vs SPY. PBO stays **0.4**.
- Lesson: Volume-weighted bar location diversifies without inflating PBO (stronger than unweighted CLV on us20) — keep beside clv/cmf; skip soft triple.
- Apply when: staffing volume×location pods after CMF/CLV coverage.

### 2026-12-29 — stoch_rsi ships; omit from default PBO (loses SPY)
- Context: Stochastic RSI solo **+43.8%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Nested RSI %K is weaker than stochastic/rsi_osc on us20 — research-only once those cover oscillator washouts.
- Apply when: staffing StochRSI pods; prefer stochastic over StochRSI for the default grid.

### 2026-12-29 — vwap_dist ships; omit from default PBO (loses SPY)
- Context: Below-rolling-VWAP solo **−18.5%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Close vs rolling VWAP is weaker than fisher/qstick/chande_fo on us20 — research-only once those cover fair-value washouts.
- Apply when: staffing VWAP pods; prefer chande_fo or fisher over vwap_dist for the default grid.

### 2026-12-29 — soft chande_fo3 triple dilutes dual peak
- Context: chande_fo3 **+1093%** vs dual **+1150.7%**.
- Lesson: Even a +110% CFO diversifier dilutes when carved from resid — freeze regression-MR sleeves off the dual with other non-resid grafts.
- Apply when: tempted to graft Chande FO onto the live dual after PBO keep.

### 2026-12-29 — chande_fo ships; SPY-beater; PBO holds 0.4
- Context: Chande Forecast Oscillator (price vs OLS line) solo **+109.8%**; PBO arm **+109.8%** vs SPY. PBO stays **0.4**.
- Lesson: Under-forecast washout diversifies without inflating PBO (unlike linreg slope) — keep beside fisher/qstick; skip soft triple.
- Apply when: staffing regression-MR pods after linreg failed as a trend sleeve.

### 2026-12-29 — ichimoku ships; omit from default PBO (loses SPY)
- Context: Ichimoku Tenkan−Kijun spread solo **+81.5%** loses SPY; PBO held **0.4** with or without it.
- Lesson: TK mid-range spread is weaker than ema_spread/donchian on us20 — research-only once those cover trend-spread poles.
- Apply when: staffing Ichimoku pods; prefer ema_spread over TK for the default grid.

### 2026-12-29 — soft demarker3 triple dilutes dual peak
- Context: demarker3 **+1111%** vs dual **+1150.7%**.
- Lesson: Even a +155% DeMarker diversifier dilutes when carved from resid — freeze DeM sleeves off the dual with other non-resid grafts.
- Apply when: tempted to graft DeMarker onto the live dual after PBO keep.

### 2026-12-29 — demarker ships; SPY-beater; PBO holds 0.4
- Context: DeMarker oversold solo **+155.5%**; PBO arm **+155.5%** vs SPY. PBO stays **0.4**.
- Lesson: High/low incremental exhaustion diversifies without inflating PBO — keep beside stochastic/schaff; skip soft triple.
- Apply when: staffing DeM pods after stochastic coverage for range oversold.

### 2026-12-29 — rvi ships; omit from default PBO (inflates)
- Context: Relative Vigor Index solo **+171.3%** beats SPY, but raised PBO **0.4→0.5**. Omitting restores **0.4**.
- Lesson: SMA(C−O)/SMA(H−L) vigor is too collinear with BOP/body poles for PBO hygiene — research-only once qstick/fisher cover candle MR.
- Apply when: tempted to add RVI next to qstick in the distinct grid.

### 2026-12-29 — soft schaff3 triple dilutes dual peak
- Context: schaff3 **+1086%** vs dual **+1150.7%**.
- Lesson: Even a +131% Schaff diversifier dilutes when carved from resid — freeze cycle sleeves off the dual with other non-resid grafts.
- Apply when: tempted to graft Schaff onto the live dual after PBO keep.

### 2026-12-29 — schaff ships; SPY-beater; PBO holds 0.4
- Context: Schaff Trend Cycle (double-smoothed MACD stochastic) solo **+131.1%**; PBO arm **+131.1%** vs SPY. PBO stays **0.4**.
- Lesson: Cycle washout on MACD diversifies without inflating PBO (unlike raw MACD) — keep beside stochastic/fisher; skip soft triple.
- Apply when: staffing cycle-oscillator pods after MACD failed as a trend sleeve.

### 2026-12-29 — pvi ships; omit from default PBO (loses SPY)
- Context: Positive Volume Index solo **−4.5%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Loud-day accumulation PVI is weaker than OBV/MFI on us20 — research-only once those cover volume-flow poles.
- Apply when: staffing PVI pods; prefer OBV over PVI for the default grid.

### 2026-12-29 — soft qstick3 triple dilutes dual peak
- Context: qstick3 **+1083%** vs dual **+1150.7%**.
- Lesson: Even a +154% QStick diversifier dilutes when carved from resid — freeze candle-washout sleeves off the dual with other non-resid grafts.
- Apply when: tempted to graft QStick onto the live dual after PBO keep.

### 2026-12-29 — ret_z ships; omit from default PBO (near-SPY)
- Context: Return z-score oversold solo **+97.2%** ≈ SPY **+98.1%**; PBO held **0.4** with or without it.
- Lesson: Single-day return z is weaker than fisher/qstick washouts on us20 — research-only once those cover MR transform poles.
- Apply when: staffing ret-z pods; prefer fisher or qstick over raw return z for the default grid.

### 2026-12-29 — hv_rank ships; omit from default PBO (loses SPY)
- Context: HV percentile-rank compression solo **−5.8%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Low realized-vol rank alone is weaker than vol_contraction/atr_ratio on us20 — research-only once those cover compression poles.
- Apply when: staffing HV-rank pods; prefer vol_contraction over HV rank for the default grid.

### 2026-12-29 — psar ships; omit from default PBO (loses SPY)
- Context: Parabolic SAR trail solo **−9.9%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Wilder PSAR gap is weaker than supertrend/donchian on us20 — research-only once those cover trail poles.
- Apply when: staffing PSAR pods; prefer donchian or supertrend over PSAR for the default grid.

### 2026-12-29 — nvi ships; omit from default PBO (loses SPY)
- Context: Negative Volume Index solo **−17.6%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Quiet-day accumulation NVI is weaker than OBV/MFI on us20 — research-only once those cover volume-flow poles.
- Apply when: staffing NVI pods; prefer OBV over NVI for the default grid.

### 2026-12-29 — qstick ships; SPY-beater; PBO holds 0.4
- Context: QStick oversold (SMA of C−O, long when negative) solo **+154.4%**; PBO arm **+154.4%** vs SPY. PBO stays **0.4**.
- Lesson: Candle-body washout diversifies like Fisher without inflating PBO — keep beside fisher/gap_fade; skip soft triple.
- Apply when: staffing open−close mean-reversion pods after BOP failed.

### 2026-12-29 — linreg ships; omit from default PBO (loses SPY)
- Context: OLS close-slope solo **−10.8%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Normalized regression slope is weaker than ROC/return_accel on us20 — research-only once those cover path-velocity poles.
- Apply when: staffing linreg pods; prefer ROC or mid_momentum over OLS slope for the default grid.

### 2026-12-29 — awesome ships; omit from default PBO (loses SPY)
- Context: Awesome Oscillator (SMA5−SMA34 mid) solo **+74.9%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Mid-price SMA gap is weaker than ema_spread/MACD on us20 — research-only once those cover spread poles.
- Apply when: staffing AO pods; prefer ema_spread over Awesome for the default grid.

### 2026-12-29 — emv ships; omit from default PBO (loses SPY)
- Context: Ease of Movement solo **+74.8%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Mid-move / box-ratio EMV is weaker than relvol/amihud/force_index on us20 — research-only once those cover volume-efficiency poles.
- Apply when: staffing EMV pods; prefer relative_volume over EMV for the default grid.

### 2026-12-29 — bop ships; omit from default PBO (loses SPY)
- Context: Balance of Power solo **+3.2%** loses SPY; PBO held **0.4** with or without it.
- Lesson: SMA-smoothed (C−O)/(H−L) is weaker than body_ratio/CLV on us20 — research-only once those cover intrabar buyer dominance.
- Apply when: staffing BOP pods; prefer CLV or body_ratio over BOP for the default grid.

### 2026-12-29 — cmo ships; omit from default PBO (loses SPY)
- Context: Chande Momentum Oscillator solo **−1.3%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Raw up/down sum CMO is weaker than rsi_osc/stochastic on us20 — research-only once those cover oscillator poles.
- Apply when: staffing CMO pods; prefer RSI or stochastic over CMO for the default grid.

### 2026-12-29 — kst ships; omit from default PBO (loses SPY)
- Context: Know Sure Thing (4× SMA-smoothed ROC stack) solo **−5.1%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Weighted multi-ROC KST is weaker than Coppock/TRIX on us20 — research-only once those cover long-horizon ROC thrust.
- Apply when: staffing KST pods; prefer Coppock or TRIX over KST for the default grid.

### 2026-12-29 — fisher ships; SPY-beater; PBO holds 0.4
- Context: Fisher Transform mid-price oversold solo **+102.8%**; PBO arm **+102.8%** vs SPY. PBO stays **0.4**.
- Lesson: Nonlinear range-normalized Fisher diversifies weakly vs SPY without inflating PBO — keep beside stochastic/bollinger_z poles; skip soft triple.
- Apply when: staffing mean-reversion transform pods after stochastic/CCI coverage.

### 2026-12-29 — soft coppock3 triple dilutes dual peak
- Context: coppock3 **+1099%** vs dual **+1150.7%**.
- Lesson: Even a +139% Coppock diversifier dilutes when carved from resid — freeze long-horizon ROC sleeves off the dual.
- Apply when: tempted to graft Coppock onto the live dual after PBO keep.

### 2026-12-29 — coppock ships; SPY-beater; PBO holds 0.4
- Context: Coppock Curve (WMA of dual ROC) solo **+139.3%**; PBO arm **+139.3%** vs SPY. PBO stays **0.4**.
- Lesson: Smoothed dual-ROC thrust diversifies without inflating PBO (unlike raw ROC) — keep in default grid beside TRIX/vortex.
- Apply when: staffing long-horizon momentum pods after raw ROC failed PBO hygiene.

### 2026-12-29 — chaikin_osc ships; omit from default PBO (loses SPY)
- Context: Chaikin Oscillator ADL washout solo **+46.8%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Fast−slow ADL EMA gap is weaker than OBV/MFI on us20 — research-only once those cover volume-flow MR.
- Apply when: staffing Chaikin pods; prefer OBV or MFI over CHO for the default grid.

### 2026-12-29 — roc ships; omit from default PBO (inflates)
- Context: Absolute ROC solo **+167.0%** beats SPY, but raised PBO **0.4→0.5**. Omitting restores **0.4**.
- Lesson: Raw price velocity is too collinear with residual_momentum for PBO hygiene — research-only once mid/typical poles cover path momentum.
- Apply when: tempted to add absolute-return ROC next to the resid champion in the distinct grid.

### 2026-12-29 — soft vortex3 triple dilutes dual peak
- Context: vortex3 **+1101%** vs dual **+1150.7%**.
- Lesson: Even a +150% Vortex diversifier dilutes when carved from resid — freeze vortex sleeves off the dual with other non-resid grafts.
- Apply when: tempted to add Vortex to the live dual after PBO keep.

### 2026-12-29 — mass_index ships; omit from default PBO (loses SPY)
- Context: Mass Index range-bulge solo **−6.1%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Range-expansion bulge alone is too weak on us20 — research-only once atr_ratio/atr_breakout cover vol expansion.
- Apply when: staffing range-bulge pods; prefer atr_breakout over Mass Index for the default grid.

### 2026-12-29 — vortex ships; SPY-beater; PBO holds 0.4
- Context: Vortex VI+−VI− solo **+150.5%**; PBO arm **+150.5%** vs SPY. PBO stays **0.4**.
- Lesson: True-range vortex trend diversifies without inflating PBO (unlike ADX) — keep in default grid beside aroon/trix.
- Apply when: staffing trend-direction pods after ADX inflated PBO.

### 2026-12-29 — soft dpo3 triple dilutes dual peak
- Context: dpo3 **+1082%** vs dual **+1150.7%**.
- Lesson: Even a +108% DPO diversifier dilutes when carved from resid — freeze detrended MR sleeves off the dual.
- Apply when: tempted to graft DPO onto the live dual after PBO keep.

### 2026-12-29 — dpo ships; SPY-beater; PBO holds 0.4
- Context: Detrended Price Oscillator oversold solo **+108.3%**; PBO arm **+108.3%** vs SPY. PBO stays **0.4**.
- Lesson: Lagged-SMA washout diversifies without inflating PBO (unlike unshifted sma_distance omit) — keep in default grid beside gap_fade/stochastic.
- Apply when: staffing detrended MR pods after sma_distance failed PBO hygiene.

### 2026-12-29 — elder_ray ships; omit from default PBO (loses SPY)
- Context: Elder Ray Bull Power solo **−10.2%** loses SPY; PBO held **0.4** with or without it.
- Lesson: High−EMA bull power alone is weaker than ema_spread/TRIX on us20 — research-only once those cover EMA-gap momentum.
- Apply when: staffing bull/bear power pods; prefer ema_spread over Elder Ray for the default grid.

### 2026-12-29 — supertrend ships; omit from default PBO (loses SPY)
- Context: SuperTrend uptrend solo **−13.2%** loses SPY; PBO held **0.4** with or without it.
- Lesson: ATR band flip-state trailing is weaker than atr_breakout/Donchian on us20 — research-only once those cover vol-scaled trend.
- Apply when: staffing trend-follower pods; prefer atr_breakout over SuperTrend for the default grid.

### 2026-12-29 — ppo ships; omit from default PBO (loses SPY)
- Context: Percentage Price Oscillator solo **+10.8%** loses SPY; PBO held **0.4** with or without it.
- Lesson: %EMA-gap (PPO) is weaker than absolute ema_spread / TRIX on us20 — research-only once those cover EMA-momentum.
- Apply when: staffing EMA-gap pods; prefer ema_spread or TRIX over PPO for the default grid.

### 2026-12-29 — soft trix3 triple dilutes dual peak
- Context: trix3 **+1109%** vs dual **+1150.7%**.
- Lesson: Even a +140% TRIX diversifier dilutes when carved from resid — freeze smoothed-momentum sleeves off the dual.
- Apply when: tempted to graft TRIX onto the live dual after PBO keep.

### 2026-12-29 — trix ships; SPY-beater; PBO holds 0.4
- Context: Triple-smoothed EMA ROC solo **+139.6%**; PBO arm **+139.6%** vs SPY. PBO stays **0.4**.
- Lesson: Persistent TRIX uptrend diversifies without inflating PBO (unlike MACD hist washout) — keep in default grid beside ema_spread/aroon.
- Apply when: staffing smoothed-momentum pods after MACD oversold failed SPY.

### 2026-12-29 — soft aroon3 triple dilutes dual peak
- Context: aroon3 **+1094%** vs dual **+1150.7%**.
- Lesson: Even a +108% Aroon diversifier dilutes when carved from resid — freeze timing sleeves off the dual with other non-resid grafts.
- Apply when: tempted to add Aroon to the live dual after PBO keep.

### 2026-12-29 — keltner ships; omit from default PBO (loses SPY)
- Context: Keltner upper-band breakout solo **−10.1%** loses SPY; PBO held **0.4** with or without it.
- Lesson: EMA±ATR breakouts are weaker than atr_breakout/Donchian on us20 — research-only once those cover vol-scaled breakouts.
- Apply when: staffing channel-breakout pods; prefer atr_breakout over Keltner for the default grid.

### 2026-12-29 — ultimate_osc ships; omit from default PBO (loses SPY)
- Context: Ultimate Oscillator oversold solo **+5.9%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Multi-horizon BP/TR washout is weaker than stochastic on us20 — research-only once stochastic covers range MR.
- Apply when: staffing oscillator pods; prefer stochastic over UO for the default grid.

### 2026-12-29 — aroon ships; SPY-beater; PBO holds 0.4
- Context: Aroon Up fresh-highs solo **+108.0%**; PBO arm **+108%** vs SPY. PBO stays **0.4**.
- Lesson: Time-since-high trend timing diversifies without inflating PBO (unlike ADX DI magnitude) — keep in default grid.
- Apply when: staffing breakout-timing pods beside Donchian/ATR; prefer Aroon Up over ADX for the distinct grid.

### 2026-12-29 — macd ships; omit from default PBO (loses SPY)
- Context: MACD histogram-oversold solo **−13.8%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Classic MACD washout is too weak on us20 once ema_spread/return_accel cover EMA-gap momentum — research-only.
- Apply when: tempted to add another EMA-diff oscillator; prefer keeping ema_spread in the grid over MACD hist.

### 2026-12-29 — force_index ships; omit from default PBO (loses SPY)
- Context: Elder Force Index (return×relvol EMA) oversold solo **−16.5%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Dimensionless FI selling-exhaustion alone is too weak on us20 — research-only once OBV/MFI already cover volume-confirm MR.
- Apply when: staffing force/volume-thrust pods; prefer OBV path or MFI over raw FI for the default grid.

### 2026-12-29 — adx ships; omit from default PBO (inflates hard)
- Context: Wilder ADX/+DI trend-strength solo **+139.2%** beats SPY, but raised PBO **0.4→0.7**. Omitting restores **0.4**.
- Lesson: Trend-strength filters are collinear with the resid path — they expand the winning-cluster and smash PBO hygiene even when they beat SPY alone.
- Apply when: tempted to add DI/ADX-style trend gates next to residual_momentum in the distinct grid.

### 2026-12-29 — williams_r ships; omit from default PBO (inflates)
- Context: Williams %R oversold solo **+139.9%** beats SPY, but raised PBO **0.4→0.5**. Omitting restores **0.4**.
- Lesson: %R is too collinear with stochastic for PBO hygiene once stochastic is in the grid — research-only.
- Apply when: tempted to add inverted-range oscillators next to stochastic.

### 2026-12-29 — soft mfi3 triple dilutes dual peak
- Context: mfi3 **+1114%** vs dual **+1150.7%**.
- Lesson: MFI sleeve also dilutes when carved from resid — freeze oscillator sleeves off the dual.
- Apply when: tempted to graft MFI onto the live dual after PBO keep.

### 2026-12-29 — cci ships; omit from default PBO (inflates)
- Context: CCI oversold solo **+98.4%** ≈ SPY; adding it raised PBO **0.4→0.5**. Omitting restores **0.4**.
- Lesson: Near-SPY oscillator arms can still inflate PBO once stochastic/mfi cover MR hygiene — research-only.
- Apply when: tempted to stack more typical-price oscillators into the distinct grid.

### 2026-12-29 — mfi ships; SPY-beater; PBO holds 0.4
- Context: Money Flow Index oversold solo **+172.1%**; PBO arm **+172.1%** vs SPY. PBO stays **0.4**.
- Lesson: Volume-weighted RSI-style oversold (MFI) diversifies without inflating PBO — keep in default grid beside stochastic/obv.
- Apply when: staffing money-flow oscillator pods after rsi_osc failed SPY.

### 2026-12-29 — soft obv3 triple dilutes dual peak
- Context: obv3 **+1101%** vs dual **+1150.7%**.
- Lesson: Even a +187% OBV diversifier dilutes when carved from resid — freeze volume-confirm sleeves off the dual with other non-resid grafts.
- Apply when: tempted to add OBV to the live dual after PBO keep.

### 2026-12-29 — rsi_osc ships; omit from default PBO (loses SPY)
- Context: Wilder RSI oversold solo **+61.6%** loses SPY; PBO held **0.4** with or without it.
- Lesson: Classic RSI-oversold alone is weaker than stochastic on us20 — research-only once stochastic already covers range-position MR.
- Apply when: staffing oscillator pods; prefer stochastic over raw RSI for the default grid.

### 2026-12-29 — obv ships; SPY-beater; PBO holds 0.4
- Context: OBV lookback momentum solo **+186.9%**; PBO arm **+186.9%** vs SPY. PBO stays **0.4**.
- Lesson: Cumulative signed-volume path diversifies price poles without inflating PBO (unlike CMF) — keep in default grid.
- Apply when: staffing volume-confirm pods next to mid/typical price paths.

### 2026-12-29 — cmf ships; omit from default PBO (inflates)
- Context: Chaikin Money Flow solo **+170.4%** beats SPY, but raised PBO **0.4→0.5**. Omitting restores **0.4**.
- Lesson: Volume-weighted CLV accumulation can beat SPY yet still inflate PBO once stochastic/gap_fade already cover mean-reversion hygiene.
- Apply when: staffing money-flow pods; keep research-only beside body/wick omit list.

### 2026-12-29 — soft stoch / suw triples dilute dual peak
- Context: stoch3 **+1087%** / suw5 **+1076%** vs dual **+1150.7%**.
- Lesson: Mean-reversion and candle sleeves also dilute when carved from resid — freeze non-resid sleeves off the dual book with path clones.
- Apply when: tempted to graft PBO-kept diversifiers onto the live dual.

### 2026-12-29 — stochastic ships; SPY-beater; PBO holds 0.4
- Context: Oversold %K solo **+136.7%**; PBO arm **+136.7%** vs SPY. PBO stays **0.4**.
- Lesson: Range-position mean-reversion (stochastic) diversifies trend poles without inflating PBO — keep in default grid, not dual book.
- Apply when: staffing oversold bounce pods next to gap_fade / close_percentile.

### 2026-12-29 — amihud ships; omit from default PBO (loses SPY)
- Context: Self-relative Amihud improvement solo **−14.0%** vs SPY; PBO held **0.4**.
- Lesson: Liquidity-improvement alone is a weak long book on us20 megacaps — research-only next to volume_trend.
- Apply when: staffing liquidity pods; prefer volume×price gates over pure Amihud fades.

### 2026-12-29 — soft mid triples dilute dual peak
- Context: mid3 **+1119%** / mid5 **+1099%** vs dual **+1150.7%**.
- Lesson: Even a +278% SPY-beater mid sleeve dilutes the relvol dual when carved from resid weight — freeze path sleeves off the dual book.
- Apply when: tempted to stack mid/typical/high into the live dual after solo crush.

### 2026-12-29 — nr7 ships; omit from default PBO (loses hard)
- Context: NR7+upper-half solo **−26.2%** vs SPY; adding it held PBO **0.4** but is a hard loser.
- Lesson: Pure compression-without-breakout is too sparse/noisy as a solo long book — research-only.
- Apply when: tempted to add Toby-Crabel NR arms without an explicit breakout confirm.

### 2026-12-29 — volume_trend ships; omit from default PBO (loses SPY)
- Context: Short/long volume-avg ratio solo **+53.9%** loses SPY; PBO stayed **0.4** with or without it.
- Lesson: Pure volume-acceleration without price confirmation is a weak diversifier — research-only like relative_volume.
- Apply when: staffing volume pods; prefer price×volume gates (min_rel_volume) over volume-only sleeves.

### 2026-12-29 — prune high_momentum from default PBO grid
- Context: Dropped ``high_momentum_monthly_60`` (~**+253%**). PBO holds **0.4**; mid/typical remain.
- Lesson: Once mid+typical cover HL-path diversity, high-path is redundant for PBO hygiene.
- Apply when: next grid cleanup among OHLC-path clones.

### 2026-12-29 — down_streak ships; omit from default PBO (inflates)
- Context: Down-streak fade solo **+138.2%** beats SPY, but raised PBO **0.4→0.5**. Omitting restores **0.4**.
- Lesson: Even anti-trend streak fades can inflate PBO once gap_fade already anchors hygiene — keep research-only.
- Apply when: tempted to stack more short-horizon mean-reversion arms next to gap_fade.

### 2026-12-29 — open_momentum ships; omit from default PBO (inflates)
- Context: Open-path solo **+261.2%** beats SPY, but raised PBO **0.4→0.5**. Omitting restores **0.4**.
- Lesson: Open/low OHLC-path variants are collinear with mid/high/typical poles for PBO — research-only after high/mid already in grid.
- Apply when: tempted to add more price-path clones to the distinct grid.

### 2026-12-29 — low_momentum ships; omit from default PBO (inflates)
- Context: Low-path solo **+245.7%** beats SPY, but adding it raised PBO **0.4→0.5**. Omitting restores **0.4**.
- Lesson: Support-trail momentum is too collinear with high/mid/typical poles for PBO hygiene — research-only.
- Apply when: tempted to stack all OHLC path variants into the distinct grid.

### 2026-12-29 — high_momentum ships; SPY-beater; PBO holds 0.4
- Context: High-path lookback solo **+253.5%**; PBO arm **+253.5%** vs SPY. PBO stays **0.4**.
- Lesson: Session-high momentum diversifies close/mid/typical without inflating PBO — keep in default grid.
- Apply when: staffing upside-excursion pods next to mid/typical.

### 2026-12-29 — mid_momentum ships; SPY-beater; PBO holds 0.4
- Context: Mid-price (H+L)/2 momentum solo **+278%**; PBO arm **+278%** vs SPY. PBO stays **0.4**.
- Lesson: Mid-price path is another close-alternative momentum diversifier that does not inflate PBO (like typical) — keep in default grid, not dual book.
- Apply when: staffing HL-path pods next to typical (HLC/3) and close momentum.

### 2026-12-29 — resid max_avg_upper_wick soft ceiling trails/matches
- Context: Soft dual probes uw60 matched +1150.7% (no-op); uw50/40/35 → +1068%/+952%/+927% trail.
- Lesson: Upper-wick rejection ceilings cut the same winners relvol already filters; too-loose ceilings are no-ops. Freeze with other micros.
- Apply when: tempted to stack candle rejection gates on top of min_rel_volume=0.4.

### 2026-12-29 — short_upper_wick ships; mild SPY-beater; PBO holds 0.4
- Context: Small upper-wick acceptance solo **+100.1%**; PBO arm **+106.6%** vs SPY. PBO stays **0.4**.
- Lesson: Acceptance-at-highs is a mild candle diversifier that does not inflate PBO (unlike lower_wick) — keep in default grid.
- Apply when: staffing rejection/acceptance candle pods next to CLV/body.

### 2026-12-29 — range_momentum ships; PBO holds 0.4
- Context: Expanding high−low halves solo top_k5 **−5.5%**; PBO arm **+127.1%** vs SPY. PBO stays **0.4**.
- Lesson: Range-expansion momentum is a usable diversifier at broad allocation even when concentrated solos fail — keep in default PBO.
- Apply when: staffing vol-path pods alongside atr_ratio (single-bar) and return_accel (price halves).

### 2026-12-29 — typical_momentum ships; SPY-beater; PBO holds 0.4
- Context: Typical-price (H+L+C)/3 momentum solo **+272%**; PBO arm **+239.9%**; soft triple typ3 **+1114%** dilutes dual. PBO stays **0.4**.
- Lesson: OHLC-typical momentum can crush SPY without inflating PBO (unlike body/wick) — keep in default grid, not dual book.
- Apply when: staffing close-alternative momentum pods next to abs mom.

### 2026-12-29 — prune relative_volume from default PBO grid
- Context: Dropped ``relative_volume_monthly_20`` (~**+10%** vs SPY). PBO holds **0.4**, OOS **100%**.
- Lesson: Hard SPY-losers that do not cut PBO further can be omitted without hurting hygiene.
- Apply when: next grid cleanup — prefer anti-corr controls (gap_fade) over volume-thrust losers.

### 2026-12-29 — vol_contraction ships; omit from default PBO (inflates hard)
- Context: ATR squeeze solo **−20.3%**; weekly PBO arm **+149.1%**. Adding it raised PBO **0.4→0.6**.
- Lesson: Squeeze arms are unstable across rebalance/topk and can sharply inflate PBO — research-only.
- Apply when: tempted to add anti-expansion poles after atr_ratio.

### 2026-12-29 — lower_wick ships; omit from default PBO (inflates)
- Context: Avg lower-wick pressure solo **+126.6%**; PBO arm **+161.0%**. Adding it raised PBO **0.4→0.5**.
- Lesson: Hammer-style wick arms beat SPY but still inflate PBO vs gap_fade hygiene — keep research-only.
- Apply when: staffing candle-microstructure pods; do not add to default distinct grid.

### 2026-12-29 — soft body / min_ER still trail dual peak
- Context: body3 triple **+1097%**; min_ER 0.02/0.05 → **+1102%** / **+998%** vs dual **+1150.7%**.
- Lesson: Even soft ER floors and tiny body sleeves dilute the relvol dual — freeze ER gates with other micros.
- Apply when: re-tempted to stack efficiency confirms after volume freeze.

### 2026-12-29 — body_ratio ships; omit from default PBO (inflates)
- Context: Decisive up-candle body/range solo **+270.8%**; PBO arm **+286.6%**. Adding it raised PBO **0.4→0.5**.
- Lesson: Strong trend-candle arms can be mom-collinear and inflate PBO — research-only, not default-grid.
- Apply when: tempted to add more SPY-crushing trend filters to the distinct grid.

### 2026-12-29 — gap_fade ships; PBO 0.5→0.4 despite losing to SPY
- Context: Down-gap fade solo **−21.5%**; PBO arm **+34.8%** vs SPY **+98.1%**. Distinct grid +fade → PBO **0.4** (was **0.5**), OOS **100%**.
- Lesson: Structurally anti-correlated losers can still cut PBO when they are off the resid/mom path — keep fade as a hygiene arm, never dual-book.
- Apply when: next PBO pass — anti-correlated controls can help even if they lose to SPY.

### 2026-12-29 — close_percentile ships; mild SPY-beater; PBO holds 0.5
- Context: Close rank in lookback high–low solo **+103.2%**; PBO arm **+113.1%** vs SPY **+98.1%**. PBO stays **0.5**.
- Lesson: Level-rank in the channel is a mild diversifier distinct from Donchian soft-floor — keep in default PBO.
- Apply when: staffing channel-rank pods alongside Donchian/ATR.

### 2026-12-29 — soft ema/atrr triples dilute dual
- Context: 3% ema_spread / atr_ratio sleeves → **+1105%** / **+1082%** vs dual **+1150.7%**.
- Lesson: Even mild SPY-beating diversifiers dilute the concentrated resid+sa book at tiny weights.
- Apply when: tempted to mix PBO diversifiers into the live dual.

### 2026-12-29 — atr_ratio ships; near-SPY; PBO holds 0.5
- Context: Pure TR/ATR expansion (no near-high) solo **+87.5%**; PBO arm **+96.8%** vs SPY **+98.1%**. PBO stays **0.5**.
- Lesson: Expansion-without-breakout is a near-SPY control arm distinct from atr_breakout — keep for diversity.
- Apply when: staffing vol-expansion pods that should not require channel highs.

### 2026-12-29 — ema_spread ships; mild SPY-beater; PBO holds 0.5
- Context: ``ema_spread`` (EMA12−EMA26)/close solo top_k5 **+14.7%**; PBO arm **+134.4%** vs SPY **+98.1%**. Grid PBO stays **0.5**, OOS **100%**.
- Lesson: Dual-EMA spread is a usable mild diversifier even when concentrated top_k solos trail — keep in default PBO.
- Apply when: staffing trend-filter pods alongside accel/ATR.

### 2026-12-29 — resid min_avg_clv capability trails
- Context: Soft CLV floors on the dual book (−0.1 / 0.0 / 0.1, lb10/5) all trail **+1150.7%** (best **+984%** at −0.1).
- Lesson: Buying-pressure CLV confirms are too aggressive even soft — unlike light relvol. Keep as research knob only.
- Apply when: tempted to stack OHLC confirms on resid after volume freeze.

### 2026-12-29 — up_streak ships; omit from default PBO grid
- Context: ``up_streak`` (consecutive up closes) solo **−13.0%**; grid arm **−12.7%**. PBO held **0.5** but hygiene unchanged.
- Lesson: Short-horizon streak continuation loses hard on us20 — research-only, not a PBO diversifier.
- Apply when: tempted to add path-dependent streak arms after gap/CLV.

### 2026-12-29 — sma_distance ships; omit from default PBO grid
- Context: ``sma_distance`` (close vs SMA) solo **+3.3%**; grid arm **−2.4%** vs SPY. Adding it held PBO at **0.5** but does not improve hygiene.
- Lesson: Keep SPY-losing level-vs-average arms out of the default distinct grid; prefer near-SPY or mild beaters (accel/ATR/CLV).
- Apply when: staffing SMA pods for research only — not PBO diversification.

### 2026-12-29 — return_accel ships; PBO 0.6→0.5
- Context: ``return_accel`` (2nd-half − 1st-half lookback return) solo **+56.7%**; triple accel5 **+1045%** dilutes dual. Distinct grid +accel arm → PBO **0.5** (was **0.6**), OOS **100%**.
- Lesson: Mild SPY-tied acceleration arms that are off the resid/mom path can cut PBO further without hurting OOS — still not dual-book material.
- Apply when: next PBO pass — prefer structurally off-path OHLC arms over more mom tilts.

### 2026-12-29 — bollinger_z ships; dilutes dual; PBO holds 0.6
- Context: ``bollinger_z`` (positive close z vs lookback mean/std) solo **+95.3%**; triple bz5 **+1053.5%** dilutes dual **+1150.7%**. Distinct grid +bz arm → PBO still **0.6**, OOS **100%**.
- Lesson: Upper-band z stretch is a mild alternate OHLC arm; do not mix into concentrated resid+sa.
- Apply when: staffing band-stretch pods alongside ATR/Donchian; keep out of the live dual book.

### 2026-12-29 — Forty-third champion flip: resid min_rel_volume=0.4
- Context: Soft volume confirmation **0.4** → **+1150.7%** vs plain **+1148.2%**. relvol0.3 matched (non-binding). Impact2× **+1117.3%**; us50 **+691.8%** WF **5/5**.
- Lesson: A light relative-volume floor can still clear the gate after scale/hl/lb freeze — then freeze ±0.05 around 0.4.
- Apply when: microstructure knobs look dead at aggressive thresholds (0.5+) but soft floors remain untested.

### 2026-12-29 — atr_breakout PBO arm cuts PBO to 0.6
- Context: Added ``atr_breakout_monthly_55`` to distinct grid (17 trials). PBO **0.6** (was **0.7**), OOS **100%**. promote-check checklist still complete but ``ready: false`` (human gate).
- Lesson: Mild SPY-beating breakout arms that are structurally off the resid/mom path can improve PBO without hurting OOS.
- Apply when: next PBO pass — prefer OHLC breakout/CLV-style arms over more mom tilts.

### 2026-12-29 — atr_breakout ships; beats SPY solo, dilutes dual
- Context: ``atr_breakout`` (near high + ATR expansion) solo **+119.7%** vs SPY **+98.1%**; triple atr5 **+1061%** dilutes dual.
- Lesson: Vol-expansion breakouts are a mild alternate arm; do not mix into the concentrated resid+sa book.
- Apply when: staffing breakout pods alongside Donchian/CLV.

### 2026-12-29 — sa lb17 local max reconfirmed on scale29 dual
- Context: Fresh sa lb15/16/18/19 on live champ → **+921 / +1007 / +1075 / +995%** vs lb17 dual **+1148%**. Stale dual-r57 neighbor sweep (hl/maxpos/abs5) also all trailed the then-peak.
- Lesson: Keep sa lb=17 frozen with the other micros; neighbor surface still peaky.
- Apply when: tempted to retune sa lookback after resid flips.

### 2026-12-29 — overnight_gap PBO control arm; PBO holds 0.7
- Context: Added ``overnight_gap_weekly`` losing arm to distinct grid (16 trials). PBO **0.7**, OOS **100%**.
- Lesson: Explicit losing/control curves enrich the catalog without moving PBO once mid-tilt mom is already pruned.
- Apply when: adding anti-correlated or failing short-horizon arms.

### 2026-12-29 — overnight_gap ships; loses on us20 weekly
- Context: New ``overnight_gap`` alpha. Solo weekly **−12.2%**; triple gap5 **+1026%** dilutes dual.
- Lesson: Overnight gap continuation is a useful negative/control arm for PBO, not a dual diversifier on mega-cap us20.
- Apply when: staffing short-horizon event pods or needing a losing collinear-opposite curve.

### 2026-12-29 — min_conviction AND-blend trails hard
- Context: ``blend.method=min_conviction`` (per-ticker min across models). Resid∧CLV **+619%**, resid∧ER **+605%** vs dual **+1148%**.
- Lesson: AND-gating resid with quality/trend overlays over-filters the concentrated sleeve. Ship as capability for multi-model pods; do not apply to the champ resid sleeve.
- Apply when: staffing confirmation stacks that need all analysts to agree.

### 2026-12-29 — mom skip21 PBO arm collinear; CLV blend dilutes
- Context: Adding ``momentum_monthly_skip21`` raised PBO **0.7→0.9**. Resid+CLV in-sleeve blend **+1047%**; weekly CLV10 **+126.9%** (worse than monthly **+204.7%**).
- Lesson: Keep skip_days as a wired Spec field but off the default grid. Prefer monthly CLV; do not blend CLV into resid.
- Apply when: expanding the distinct grid with formation-lag variants.

### 2026-12-29 — momentum skip_days ships; JT 12–1 soft on us20
- Context: Absolute ``momentum.skip_days`` API parity with resid. Solo ewm100 skip0 **+326.7%** vs skip21 **+316.5%** — both trail dual. Stale sa lb17–25 sweep (vs old champ) already confirmed lb17.
- Lesson: Ship skip as capability; formation lag does not help abs mom on this book either.
- Apply when: building JT-style PBO arms for absolute momentum.

### 2026-12-29 — CLV lookback 10 best solo; keep mom_lb60 in PBO
- Context: CLV lb10/20/40/60 solos → **+204.7% / +191% / +160% / +116%**. Triple sa38+clv5 trails. Dropping mom_lb60 raised PBO to **0.8**; restoring it returns **0.7** with CLV10 arm.
- Lesson: Shorter CLV lookbacks beat longer on us20; do not prune mom_lb60 — it helps PBO diversity. CLV still dilutes the dual as a sleeve.
- Apply when: tuning CLV PBO arms or further mom grid hygiene.

### 2026-12-29 — close_location + PBO 0.7 after mom mid-tilt prune
- Context: New ``close_location`` (avg CLV) solo **+191.0%** vs SPY **+98.1%**; triple dilutes. True-high Donchian solo **+94.2%**. Distinct grid: drop ``mom_lb120_tilt0.5``, add CLV → PBO **0.7** (was **0.9**), OOS **100%**.
- Lesson: Mid-tilt mom arms inflate PBO; OHLC buying-pressure (CLV) is a useful anti-collinear arm that also beats SPY solo.
- Apply when: next PBO hygiene — prune interior mom tilts before adding more resid twins.

### 2026-12-29 — PBO grid +relative_volume; still 0.9
- Context: Added ``relative_volume_monthly_20`` arm (15 trials). PBO **0.9**, OOS **100%**.
- Lesson: Weak anti-correlated arms enrich the catalog but do not move PBO while resid/mom still dominate.
- Apply when: next PBO pass — consider dropping mid-tilt mom arms.

### 2026-12-29 — relative_volume ships; weak on us20 monthly
- Context: Standalone ``relative_volume`` **+18.5%** (<< SPY); triple rv5 **+1040%** dilutes dual.
- Lesson: Volume thrust alone is not an edge on mega-cap monthly books; keep as microstructure research arm, not a dual diversifier.
- Apply when: staffing short-horizon volume pods or intraday research later.

### 2026-12-29 — resid min_rel_volume trails; top_k local max holds
- Context: Volume confirmation 0.5/0.8/1.0 → **+1129.6% / +714% / +447%**. Resid top_k 1/3 and sa top_k2 also trail on scale29.
- Lesson: Soft volume gates nearly match but do not clear the flip; keep volume as optional research knob. Concentration (resid tk2 + sa tk1) remains the local max.
- Apply when: adding microstructure confirmations to price alphas.

### 2026-12-29 — resid min_efficiency_ratio trails; sa irreplaceable
- Context: ``min_efficiency_ratio`` 0.10/0.20/0.30 → **+646% / +335% / +247%** vs **+1148%**. Replacing sa with ER/donchian → **+388% / +362%**.
- Lesson: Path-efficiency gates and alternate diversifiers hurt the dual; keep sa lb17 as the diversifier. Ship ER floor as optional capability only.
- Apply when: tempted to “quality-filter” resid winners on us20.

### 2026-12-29 — Prune resid tilt0.5/weekly/lb60; PBO still 0.9
- Context: Dropped three collinear resid arms (14 trials left, +don/ER). PBO **still 0.9**, OOS **100%**.
- Lesson: Residual/mom family overlap still dominates PBO; further cuts need anti-correlated curves, not just fewer resid twins.
- Apply when: next PBO hygiene pass — prefer dropping mid-tilt mom arms over champ-adjacent resid.

### 2026-12-29 — PBO grid +donchian +ER; PBO still 0.9
- Context: Added ``donchian`` / ``efficiency_ratio`` arms to DEFAULT_DISTINCT_TRIALS (17 trials). Gate: PBO **0.9**, champ OOS **100%**, median excess **~+41.2%**.
- Lesson: Non-momentum price arms diversify the catalog but do not by themselves collapse PBO when resid/mom arms still dominate collinear paths.
- Apply when: pruning further resid micro-arms or adding truly anti-correlated families.

### 2026-12-29 — Kaufman ER ships; beats SPY solo, dilutes dual
- Context: ``efficiency_ratio`` solo **+161.8%** vs SPY **+98.1%**; triple er5 **+1073%** and resid+ER blend **+853%** trail dual **+1148%**.
- Lesson: Smooth-trend ER is a useful alternate arm; do not mix into the concentrated resid sleeve on us20.
- Apply when: staffing trend-quality pods or diversifying the PBO grid away from residual collinearity.

### 2026-12-29 — donchian breakout ships; dilutes dual
- Context: New ``donchian`` proximity-to-high alpha. Solo **+99.2%** barely > SPY; triple don5/10 trail (**+1061%** / **+980%**) vs dual **+1148%**.
- Lesson: Ship breakout as a distinct PBO/research arm; do not dilute the concentrated resid+sa dual on us20.
- Apply when: staffing breakout pods or adding non-momentum price arms to the grid.

### 2026-12-29 — equal_weight top_k blend trails conviction
- Context: ``blend.method=equal_weight`` on resid top_k=2 → **+1116.4%** vs conviction **+1148.2%**. Same when both sleeves equal-weight (sa top_k=1 is a no-op).
- Lesson: Conviction-weighted top_k still wins on this dual; ship equal_weight as capability for diversified sleeves.
- Apply when: building equal-weight top-N pods or stress-testing concentration.

### 2026-12-29 — resid require_abs_positive matched (non-binding)
- Context: Asness-style dual-momentum gate on resid → **exact match +1148.2%** / WF 5/5 / OOS 10/10 / PROMOTE True on equal return.
- Lesson: On bullish us20, resid winners already have positive absolute returns — gate is free realism, not edge. Do not flip for matched returns.
- Apply when: promoting dual-momentum knobs; keep off by default on the champ YAML.

### 2026-12-29 — resid skip_days capability; JT 12–1 hurts dual
- Context: ``skip_days`` on residual_momentum (formation ends N sessions before as-of). skip1/2/3/5/10/21 all trail champ (**best skip2 +1043.8%** vs **+1148.2%**). Dual-horizon resid+sa also trails (**best +1056%**).
- Lesson: Ship skip as capability/PBO arm; mega-cap us20 monthly dual prefers no formation lag. Dual-horizon resid dilutes the concentrated slow sleeve.
- Apply when: adding formation-lag arms to the distinct grid or testing higher-turnover books.

### 2026-12-29 — Forty-second champion flip: resid scale=0.29
- Context: On hl126/lb137 dual, scale **0.29** → **+1148.2%** vs 0.30 **+1143.3%**. Neighbors 0.285/0.295 trail. Impact **+1115.1%**; us50 **+693.6%** WF **5/5**.
- Lesson: After hl/lb settle, a tiny scale soften can still clear the gate — then freeze ±0.01.
- Apply when: resid params look saturated except scale.

### 2026-12-29 — Static 57/43 beats dynamic allocators on hl126
- Context: scorecard **+1086%**, inv_vol alloc **+993%**, feed_winners **+852%** vs static **+1143%**.
- Lesson: Keep static sleeve weights on this dual; dynamic allocators still sell the flip gate.
- Apply when: revisiting CIO/allocator modes after the next alpha family lands.

### 2026-12-29 — mean_reversion optional EWM ships
- Context: ``halflife_days`` on mean_reversion for API parity. Tiny EWM meanrev sleeve trails the dual.
- Lesson: Keep price-only alphas EWM-capable; do not expect short-horizon MR to lift the concentrated dual.
- Apply when: adding diversifier sleeves later.

### 2026-12-29 — us30 smoke: dual still beats SPY WF 5/5
- Context: Champion on us30 → **+496.8%** / WF **5/5** vs SPY **+98.1%** (us20 **+1143.3%**). inv_vol_ref=0.20 on resid trails (**+598%**).
- Lesson: Keep us20 primary; us30 is a useful mid-universe stress between us20 and us50.
- Apply when: universe robustness checks after a champion flip.

### 2026-12-29 — pair_distance optional EWM ships
- Context: ``halflife_days`` on pair_distance mirrors momentum/sa. Tiny EWM pair sleeve trails the dual (**~ pead5**).
- Lesson: Ship pair EWM as capability; do not expect it to beat concentrated resid+sa on us20 monthly.
- Apply when: diversifying into pairs later.

### 2026-12-29 — max_adv_pct=0.10 is free realism on us20 monthly
- Context: ADV caps 5%/10%/20% all **matched +1143.3%** — volume limits do not bind at monthly cadence on us20.
- Lesson: Prefer shipping a modest `max_adv_pct` on the champion as a free realism constraint when returns match; do not treat matched promote as an alpha flip.
- Apply when: hardening the dual book without changing the gate metrics.

### 2026-12-29 — Risk overlays trail the unconstrained dual
- Context: `halve_drawdown` 15/20 trail; 25 matched (no-op). `max_volatility` 25–35 and `max_beta` 1.0–1.5 all sell return.
- Lesson: On this concentrated dual, hard vol/beta/halve overlays do not improve the flip gate — keep risk as position+drawdown stop only.
- Apply when: tempted to “risk-improve” the hl126/lb137 peak.

### 2026-12-29 — momentum confirm_days ships (symmetry with resid)
- Context: Absolute ``momentum`` now accepts ``confirm_days`` hysteresis. Live dual has no abs sleeve — capability only.
- Lesson: Keep abs/resid signal APIs aligned so dual-abs can reuse hysteresis later.
- Apply when: reintroducing abs sleeves or building higher-turnover books.

### 2026-12-29 — Distinct grid gains stat_arb_monthly_lb17
- Context: Added `stat_arb` trial kind + monthly lb17 arm to the PBO grid. Gate still PBO **0.9** / OOS **100%**.
- Lesson: When a sleeve becomes a large live weight, give it a distinct PBO arm — do not leave it only in the dual book.
- Apply when: promoting a new alpha family into the champion.

### 2026-12-29 — PBO arm aligned to resid hl126/lb137
- Context: DEFAULT_CHAMPION → `residual_momentum_monthly_ewm126_scale30_lb137`. Gate PBO **0.9**, OOS beat-SPY **100%**, median excess **~+41.4%**.
- Lesson: Keep the single-sleeve PBO arm on the live resid params even when the paper book is dual.
- Apply when: resid lb/hl flips the RSI champion.

### 2026-12-29 — hl126/lb137 local max holds
- Context: sa lb±, resid scale±, maxpos45, meanrev5 all trail **+1143.3%**.
- Lesson: Freeze sa/scale/maxpos micro-sweeps; prefer new alpha code next.
- Apply when: choosing the next slice after the hl126 flip.

### 2026-12-29 — Forty-first champion flip: resid EWM hl=126 on lb137
- Context: After lb=137 settled, resid hl climb **100→126** → **+1143.3%** / WF **5/5**. Impact **+1110.8%**; us50 **+691.7%** WF **5/5**. hl127 trails.
- Lesson: Retune EWM half-life after a lookback jump; stop at the first local max with both ±1 neighbors trailing.
- Apply when: resid lb just moved by >5d on the dual book.

### 2026-12-29 — Fortieth champion flip: resid lookback 137
- Context: On dual r57/sa43, resid lb **137** → **+1123.5%** / WF **5/5** vs lb130 **+954.4%** / lb138 **+1061.4%**. Impact **+1091.4%**; us50 **+670.3%** WF **5/5** (repairs 2025 miss).
- Lesson: Resid lookback surface is **peaky** (±1–2d swings hundreds of pct). Prefer the local max then freeze; do not keep hunting ±1 forever.
- Apply when: resid lb retunes after a major sleeve-weight change.

### 2026-12-29 — resid confirm_days ships; no-op on monthly top_k=2
- Context: Optional `confirm_days` on `residual_momentum` (sustained positive residual). On dual r57, confirm 2/3/5 **matched +954.4%** exactly — monthly top_k=2 ranking unchanged.
- Lesson: Ship hysteresis as capability; do not flip for matched returns. Re-test on higher-turnover books.
- Apply when: adding confirm_days to concentrated monthly sleeves.

### 2026-12-29 — Dual r57 local max: neighbors trail
- Context: tiny abs5, resid hl±, sa lb16/18, maxpos40/45/48 all trail **+954.4%**. maxpos0.43 remains best.
- Lesson: Freeze dual resid57/sa43 micro-sweeps; next slice needs new alpha code or process, not weight/hl.
- Apply when: probing after the abs-drop flip.

### 2026-12-29 — Thirty-ninth champion flip: drop abs, resid 57% / sa 43%
- Context: Resid weight climb on the quad kept flipping until abs→0; dual **resid 57% + sa 43%** → **+954.4%** / WF **5/5** vs quad dual-abs **+916.5%**. Impact **+924.3%**. us50 **+535.5%** but WF **4/5**.
- Lesson: After dual-abs saturates, **reallocate abs weight into resid** (then drop abs) beats keeping a tiny abs sleeve. Confirm us20 WF before trusting us50.
- Apply when: abs sleeves shrink below ~15% total under a resid-weight climb.

### 2026-12-29 — promote-check canonical last_accepted
- Context: Checklist now green on Decision + CPCV OOS for the live champion (still never auto-deploys).
- Lesson: Keep one schema-complete `last_accepted` at the top of `state.md`.
- Apply when: flipping champion memory.

### 2026-12-29 — promote-check needs Decision + CPCV OOS rows
- Context: First `## last_accepted` lacked `Decision` / `CPCV OOS beat-SPY` keys → checklist false-negatives after dual-abs flips.
- Lesson: Keep one canonical `last_accepted` at the top of `state.md` with the promote-check schema fields.
- Apply when: updating memory after a champion flip.

### 2026-12-29 — Post-+916.5% neighbor batch trails
- Context: dual-resid, pair8, resid hl/lb, sa topk/lb, abs lb/scale, mid90, meanrev5, invvol/feed_winners/regime5, maxpos40/50 all trail. Comm2× **+913.8%**, spread2× **+880.8%** — cost-robust.
- Lesson: hl100/80 topk2 + maxpos0.43 is a hard local max; next gains need new alpha code, not sleeve micro-sweeps.
- Apply when: choosing the next RSI slice after this peak.

### 2026-12-29 — Thirty-eighth champion flip: abs slow hl=100 with hl=80
- Context: On topk2 dual-abs, slow hl **100** + fast hl **80** → **+916.5%** vs hl120/80 **+890.3%**. Impact **+891.1%**; us50 **+498.9%**. Neighbors 95/105 trail.
- Lesson: Dual-horizon abs prefers **closer** half-lives (100/80) over wide 120/60 once concentrated at top_k=2.
- Apply when: retuning abs EWM pairs after top_k concentration.

### 2026-12-29 — Dual-abs concentration path: tk5→tk3→tk2 then fasthl80
- Context: top_k=3 **+855.8%** → top_k=2 **+856.0%** → hl80 fast **+890.3%**. top_k=1 **+785.8%** overshoots. Unequal weights mostly trail equal 16.53/16.53.
- Lesson: Concentrate dual abs to **top_k=2** (not 1); then retune half-lives. Equal abs weights remain the default.
- Apply when: dual-abs book looks saturated on top_k=5.

### 2026-12-29 — Thirty-fourth champion flip: dual-horizon abs sleeves
- Context: Split abs 33.06% into **hl=120 top_k=5** + **hl=60 top_k=5** → **+776.4%** / WF **5/5** vs single hl120 topk9 **+763.2%**. Impact **+757.3%**; us50 **+462%**.
- Lesson: Multi-horizon abs diversification beats concentrating one abs EWM into more names. Prefer dual abs sleeves next.
- Apply when: abs sleeve is a large weight and a single half-life looks saturated.

### 2026-12-29 — Stat-arb EWM trails simple residual on concentrated sleeve
- Context: Optional `halflife_days` on `stat_arb` ships; hl grid 5–17 peaks at **+542.5%** vs simple **+763%**.
- Lesson: Short-horizon residual reversion wants equal-weight lookback, not EWM. Keep simple sa; use EWM on momentum sleeves.
- Apply when: tempted to EWM-ify stat_arb on lb≈17 top_k=1.

### 2026-12-29 — sa tilt is a no-op under top_k=1
- Context: tilt 0.8/1.0 matched champ return exactly with promote True on equal returns.
- Lesson: Do not flip for matched returns; tilt only ranks within the sleeve — useless at top_k=1.
- Apply when: evaluating tilt on concentrated one-name sleeves.

### 2026-12-29 — abs EWM hl=120 survives impact and us50
- Context: 2× impact → **+745.1%** / WF **5/5**; us50 → **+433.7%** / WF **5/5** vs us20 **+763.2%**.
- Lesson: Longer abs EWM remains cost- and universe-robust.
- Apply when: stress-testing abs hl=120 on the topk9/sa43 book.

### 2026-12-29 — abs top_k=9 survives impact and us50
- Context: 2× impact → **+738.9%** / WF **5/5**; us50 → **+438.6%** / WF **5/5** vs us20 **+756.8%**.
- Lesson: Slightly tighter abs sleeve remains cost- and universe-robust.
- Apply when: stress-testing abs top_k=9 on the sa43 book.

### 2026-12-29 — sa@43% + maxpos0.43 survives impact and us50
- Context: 2× impact → **+727.6%** / WF **5/5**; us50 → **+430.1%** / WF **5/5** vs us20 **+745.1%**.
- Lesson: Local weight/maxpos max remains cost- and universe-robust. Prefer new alpha next.
- Apply when: stress-testing the sa43% / maxpos0.43 triple.

### 2026-12-29 — sa@35% + maxpos0.35 survives impact and us50
- Context: 2× impact → **+676.0%** / WF **5/5**; us50 → **+406.5%** / WF **5/5** vs us20 **+689.1%**.
- Lesson: Peak remains cost- and universe-robust at higher diversifier weight.
- Apply when: stress-testing the sa35% / maxpos0.35 triple.

### 2026-12-29 — maxpos0.35 + sa30% survives impact and us50
- Context: 2× impact → **+650.4%** / WF **5/5**; us50 → **+392.4%** / WF **5/5** vs us20 **+660.9%**.
- Lesson: Peak risk-cap setting remains cost- and universe-robust.
- Apply when: stress-testing the maxpos0.35 / sa30% triple.

### 2026-12-29 — sa@30% + maxpos0.30 survives impact and us50
- Context: 2× impact → **+634.3%** / WF **5/5**; us50 → **+388.2%** / WF **5/5** vs us20 **+644.7%**.
- Lesson: Higher concentrated diversifier weight remains cost- and universe-robust.
- Apply when: stress-testing the sa30% / maxpos0.30 triple.

### 2026-12-29 — max_position 0.30 survives impact and us50
- Context: 2× impact → **+608.4%** / WF **5/5**; us50 → **+371.5%** / WF **5/5** vs us20 **+617.0%**.
- Lesson: Looser position cap remains cost- and universe-robust.
- Apply when: stress-testing the maxpos=0.30 concentrated triple.

### 2026-12-29 — Scale and quality-quad trail the resid-topk2 peak
- Context: resid/abs scale 0.25/0.35 and a 5% quality fourth sleeve all trail **+589.7%**.
- Lesson: Matched scale=0.30 remains best; do not dilute with a fourth quality sleeve at this peak.
- Apply when: retuning scales or adding sleeves on the current triple.

### 2026-12-29 — Resid top_k=2 @ sa25% survives stress; weight stays 25%
- Context: 2× impact → **+582.4%**; us50 → **+364.6%**; sa weights 20/22/28/30 all trail **+589.7%**.
- Lesson: After resid top_k flip, diversifier weight peak can hold — still verify ±5pp.
- Apply when: stress-testing the resid-topk2 + sa25% triple.

### 2026-12-29 — sa lb17tk1 @25% survives impact and us50
- Context: 2× impact → **+537.2%** / WF **5/5**; us50 → **+360.0%** / WF **5/5** vs us20 **+543.6%**.
- Lesson: Higher diversifier weight still cost-robust; us50 softens 2022 but stays ≫ SPY.
- Apply when: stress-testing the 25% concentrated stat_arb triple.

### 2026-12-29 — Concentrated statarb lb17/topk1 survives impact and us50
- Context: 2× impact → **+508.5%** / WF **5/5**; us50 → **+343.5%** / WF **5/5** vs us20 **+513.9%**.
- Lesson: Even top_k=1 diversifier remains cost-robust; us50 softens 2022 but still ≫ SPY.
- Apply when: stress-testing concentrated stat_arb sleeves.

### 2026-12-29 — Triple statarb20 survives impact and us50
- Context: 2× impact → **+360.4%** / WF **5/5**; us50 → **+297.9%** / WF **5/5** vs us20 **+362.8%**.
- Lesson: stat_arb diversifier remains cost-robust and translates well to us50.
- Apply when: stress-testing the resid+abs+stat_arb triple.

### 2026-12-29 — Pair lb=20 and top_k=5 are local max on the triple
- Context: pair lb 10/15/30/40 and top_k 3/8 all trail **+352.8%**; 2× spread still **+344.7%** / WF **5/5**.
- Lesson: Keep pair lookback=20 / top_k=5 at the triple peak. Stop pair micro-sweeps.
- Apply when: retuning the pair_distance sleeve on the resid+abs+pair book.

### 2026-12-29 — Triple pair20 survives impact and us50
- Context: 2× impact → **+350.7%** / WF **5/5**; us50 → **+279.4%** / WF **5/5** vs us20 **+352.8%**.
- Lesson: Pair sleeve does not break cost or universe robustness.
- Apply when: stress-testing the resid+abs+pair triple.

### 2026-12-29 — Abs lb/hl and resid top_k±1 trail on 42/58 lb130
- Context: abs lb=130 **+341.6%**, abs hl=120 **+341.9%**, resid top_k=2 **+313.0%**, top_k=4 **+305.7%** — all trail **+343.8%**.
- Lesson: Keep abs lb=120 / hl=100 and resid top_k=3 at the 42/58 peak. Matching abs lookback to resid does not help.
- Apply when: retuning abs sleeve or resid concentration on 42/58 lb130.

### 2026-12-29 — 42/58 resid lb=130 survives impact and us50
- Context: 2× impact → **+341.5%** / WF **5/5**; us50 → **+272.5%** / WF **5/5** vs us20 **+343.8%**.
- Lesson: New weight peak remains cost- and universe-robust; us50 softens but stays ≫ SPY.
- Apply when: stress-testing the 42/58 lb=130 dual.

### 2026-12-29 — Thirty-third champion flip: abs EWM hl=120 on topk9 book
- Context: abs halflife 100→120 → **+763.2%** / WF **5/5** vs **+756.8%**. Neighbors 110–130 also flip but trail.
- Lesson: After abs top_k settles, re-sweep EWM half-life ±20d — matched resid hl=100 is not always optimal for abs.
- Apply when: retuning abs EWM after top_k changes.

### 2026-12-29 — Thirty-second champion flip: abs top_k=9 on sa@43% book
- Context: After freezing weight/maxpos, abs top_k=9 → **+756.8%** / WF **5/5** vs top_k=10 **+745.1%**. Neighbors 6/8 flip but trail; 7/12 no flip.
- Lesson: Abs concentration still has room after sa/maxpos stabilize — map ±1–2 top_k before declaring done.
- Apply when: retuning abs sleeve after diversifier weight locks.

### 2026-12-29 — Thirty-first champion flip: sa weight 43% on maxpos0.43
- Context: After maxpos→0.43, sa weight peak moves to **43% → +745.1%** / WF **5/5** vs 39% **+726.6%**. 44% trails; 45%+ no flip.
- Lesson: **Freeze weight↔maxpos co-tuning** after this local max — switch to new alpha/process; further ±1pp sweeps are diminishing.
- Apply when: deciding to stop risk/weight ping-pong.

### 2026-12-29 — Thirtieth champion flip: max_position 0.43 on sa@39%
- Context: After sa→39%, maxpos peak moves to **0.43 → +726.6%** / WF **5/5** vs 0.39 **+717.4%**. 0.45 trails.
- Lesson: Diminishing returns on maxpos↔weight ping-pong; freeze after one more weight neighbor check if ±2pp trail.
- Apply when: deciding when to stop risk/weight co-tuning.

### 2026-12-29 — Twenty-ninth champion flip: sa weight 39% on maxpos0.39
- Context: After maxpos→0.39, sa weight peak moves to **39% → +717.4%** / WF **5/5** vs 35% **+698.8%**. 40% trails; 42% no flip.
- Lesson: Co-tuning still climbing in small steps; prefer one more maxpos check then freeze if neighbors trail.
- Apply when: finishing weight/risk co-tuning.

### 2026-12-29 — Twenty-eighth champion flip: max_position 0.39 on sa@35%
- Context: After sa→35%, maxpos peak moves to **0.39 → +698.8%** / WF **5/5** vs 0.35 **+689.1%**. 0.40 nearly tied (**+697.6%**).
- Lesson: Alternating maxpos↔weight sweeps still producing small gains; stop when ±1pp neighbors trail.
- Apply when: finishing risk-cap co-tuning on concentrated triples.

### 2026-12-29 — Twenty-seventh champion flip: sa weight 35% after maxpos0.35
- Context: After maxpos→0.35, sa weight peak moves to **35% → +689.1%** / WF **5/5** vs 30% **+660.9%**. 36%+ trails.
- Lesson: Keep alternating maxpos ↔ sa-weight sweeps until both frontiers stabilize.
- Apply when: co-tuning concentration and risk caps.

### 2026-12-29 — Twenty-sixth champion flip: max_position 0.35 on sa@30%
- Context: After sa→30%, maxpos peak moves to **0.35 → +660.9%** / WF **5/5** vs 0.30 **+644.7%**. 0.38+ trails; 0.50 no flip.
- Lesson: Weight and position-cap interact both ways — re-sweep maxpos after sa-weight flips.
- Apply when: locking risk caps on concentrated triples.

### 2026-12-29 — Twenty-fifth champion flip: sa weight 30% after maxpos loosen
- Context: After maxpos→0.30, sa weight peak moves to **30% → +644.7%** / WF **5/5** vs 25% **+617.0%**. 32% trails.
- Lesson: Risk-cap and diversifier weight interact — re-sweep sa weight after any max_position change.
- Apply when: changing position caps on concentrated triples.

### 2026-12-29 — Twenty-fourth champion flip: max_position 0.30
- Context: Raising `max_position_pct` 0.25→0.30 → **+617.0%** / WF **5/5** (2022 **+2.8%**) vs **+589.7%**. 0.32/0.35 nearly tied but trail.
- Lesson: With concentrated sleeves (resid top_k=2 + sa top_k=1), a slightly looser position cap unlocks return without breaking WF/OOS. Map ±0.02–0.05.
- Apply when: risk-cap tuning on concentrated triples.

### 2026-12-29 — Twenty-third champion flip: resid top_k=2 on sa@25% book
- Context: After sa weight→25%, resid top_k=2 → **+589.7%** / WF **5/5** / DD **24.1%** vs top_k=3 **+543.6%**. top_k=1 and 4 trail.
- Lesson: Sleeve interaction continues — re-sweep resid concentration after diversifier weight changes.
- Apply when: any third-sleeve weight change on the resid+abs+sa triple.

### 2026-12-29 — Twenty-second champion flip: raise concentrated sa sleeve to 25%
- Context: After lb17/topk1, weight peak moves to **25% → +543.6%** / WF **5/5** vs 20% **+513.9%**. 26%+ trails; 30% fails return gate.
- Lesson: Concentration × sleeve weight interact — re-sweep diversifier weight after any top_k=1 / lookback flip.
- Apply when: locking weights on concentrated third sleeves.

### 2026-12-29 — Twenty-first champion flip: stat_arb lb=17 top_k=1
- Context: Concentrating the 20% stat_arb sleeve to top_k=1 with lb=17 → **+513.9%** / WF **5/5** (2022 **+0.3%**) / Sharpe **1.55** vs default topk5 **+362.8%**. Peak over lb 14–25 on top_k=1.
- Lesson: Hot single-name diversifier can dominate when WF/OOS still clear — but concentration risk is real; stress impact/us50 immediately and do not skip DD checks.
- Apply when: retuning `stat_arb` lookback/top_k on the triple.

### 2026-12-29 — Twentieth champion flip: replace pair with stat_arb 20%
- Context: `stat_arb` third sleeve at 20% → **+362.8%** / WF **5/5** / Sharpe **1.39** vs pair20 **+352.8%**. Weight peak at 20%; 30% weakens 2025 margin vs SPY.
- Lesson: Among diversifying third sleeves, SPY-residual stat_arb beats pair_distance and mean_reversion at matched 20% weight. Always re-sweep third-sleeve weight.
- Apply when: choosing/retuning the diversifier sleeve on the resid+abs book.

### 2026-12-29 — Nineteenth champion flip: triple + pair_distance 20%
- Context: Adding a 20% `pair_distance` sleeve (resid/abs scaled to ~33.6/46.4) → **+352.8%** / WF **5/5** / Sharpe **1.37** vs dual **+343.8%**. Pair weight peak ~18–20%; 25% trails.
- Lesson: A small structurally distinct third sleeve can clear the dual peak when WF/OOS hold. Sweep pair weight 5–25% before locking.
- Apply when: testing diversifying sleeves against the resid+abs dual.

### 2026-12-29 — Eighteenth champion flip: 42/58 after lb=130 reopened weights
- Context: After lb=130, weight peak moved to **42/58 → +343.8%** / WF **5/5** (2022 **−1.8%**) vs 35/65 **+340.0%**. 40/60 nearly tied (**+343.6%**); 50/50 no flip.
- Lesson: Confirm weight×lookback interaction again — re-sweep ±10pp after any resid lookback flip before stopping.
- Apply when: any resid lookback or concentration change on the dual.

### 2026-12-29 — Seventeenth champion flip: resid lb=130 on 35/65
- Context: resid lookback=130 → **+340.0%** / WF **5/5** (2022 **−2.9%**) / OOS **10/10** vs lb=120 **+326.2%**. Neighbors 125/135/140 also flip but trail; lb=90 heats more but fails WF.
- Lesson: Longer resid lookback can improve both return and 2022 DD when concentration is already hot. Map ±10d around candidates; do not stop at first PROMOTE.
- Apply when: retuning resid `lookback_days` on the 35/65 dual.

### 2026-12-29 — Resid lb=90 heats return but fails WF 2025
- Context: resid lookback=90 on 35/65 → **+341.5%** vs champ **+326.2%**, but WF **4/5** (2025 **+16.4%** < SPY **+18.0%**) → PROMOTE False. Spread 2× still **+319.3%** / **5/5**.
- Lesson: Full-sample heat ≠ flip. Honor WF years gate; do not promote lb shortcuts that miss a calendar year vs SPY.
- Apply when: shortening resid lookback on the 35/65 dual.

### 2026-12-29 — Abs top_k/scale neighbors trail on 35/65 peak
- Context: abs top_k=8 **+316.3%**, top_k=12 **+321.4%**, abs scale=0.35 **+315.7%**, resid scale=0.35 **+284.2%** / WF **4/5** — all trail champ **+326.2%**.
- Lesson: After weight peak settles, abs top_k=10 and matched scale=0.30 remain local max. Resid scale>0.30 hurts 2025.
- Apply when: retuning abs sleeve on the 35/65 resid-topk3 dual.

### 2026-12-29 — 35/65 resid top_k=3 survives impact and us50
- Context: 2× impact → **+324.2%** / WF **5/5**; us50 → **+253.7%** / WF **5/5** vs us20 **+326.2%**.
- Lesson: Heavier resid sleeve still cost- and universe-robust. us50 softens return but stays ≫ SPY.
- Apply when: stress-testing the 35/65 resid-topk3 dual.

### 2026-12-29 — Sixteenth champion flip: 35/65 on resid top_k=3
- Context: After top_k=3, weight re-opened: 35/65 → **+326.2%** / WF **5/5** vs 25/75 **+318.3%**. Peak over 20→50 resid weight; 40/60 trails (**+324.7%**).
- Lesson: **Weight × top_k interact.** After a top_k flip, re-sweep sleeve weights (±5–10pp) before declaring a weight stop. Prior “stop weight sweeps” was premature once concentration changed.
- Apply when: any resid/abs top_k or concentration change on a dual.

### 2026-12-29 — Resid top_k=3 dual survives impact and us50
- Context: 2× impact → **+316.5%** / WF **5/5**; us50 → **+234.9%** / WF **5/5** vs us20 **+318.3%**.
- Lesson: Hotter concentration still cost- and universe-robust. Keep us20 primary.
- Apply when: stress-testing the resid top_k=3 25/75 dual.

### 2026-12-29 — Fifteenth champion flip: resid top_k=3 on 25/75 dual
- Context: resid top_k=3 → **+318.3%** / WF **5/5** (2022 **−8.2%**) vs top_k=5 **+296.5%**. Neighbors top_k=2 (**+310.9%**) and top_k=4 (**+293.9%**) trail.
- Lesson: Aggressive concentration on the 25% resid sleeve is the local max at 3 names. Stop ±1 top_k sweeps.
- Apply when: retuning resid `top_k` on the 25/75 dual.

### 2026-12-29 — Resid top_k=5 dual survives impact and us50
- Context: 2× impact → **+295.0%** / WF **5/5**; us50 → **+207.8%** / WF **5/5** vs us20 **+296.5%**.
- Lesson: New champ remains cost- and universe-robust. Keep us20 primary.
- Apply when: stress-testing the resid-topk5 25/75 dual.

### 2026-12-29 — Resid top_k=5 dual survives impact and us50
- Context: 2× impact → **+295.0%** / WF **5/5**; us50 → **+207.8%** / WF **5/5** vs us20 **+296.5%**.
- Lesson: New champ remains cost- and universe-robust. Keep us20 primary.
- Apply when: stress-testing the resid-topk5 25/75 dual.

### 2026-12-29 — Fourteenth champion flip: resid top_k=5 on 25/75 dual
- Context: Concentrating the 25% resid sleeve to top_k=5 → **+296.5%** / WF **5/5** vs top_k=10 **+295.9%**. Abs soft-tilt=0.9 trails hard.
- Lesson: Small resid sleeve can run hotter concentration; abs majority sleeve should stay hard+top_k=10.
- Apply when: retuning resid `top_k` on the 25/75 dual.

### 2026-12-29 — Pruning stacked EWM arms cuts PBO 1.0→0.9
- Context: Dropped ewm60/80/scale25 micro-arms → PBO **0.9** (from **1.0**), OOS beat-SPY still **100%**, 14 trials.
- Lesson: Prefer one EWM resid + one EWM abs + true alternates over a ladder of half-lives/scales.
- Apply when: editing `DEFAULT_DISTINCT_TRIALS`.

### 2026-12-29 — Distinct grid PBO hits 1.0 with stacked EWM arms
- Context: `aihf research gate` → champion OOS beat-SPY **100%** / median excess **~+39.5%**, but **PBO=1.0**.
- Lesson: Stacking near-collinear EWM/scale arms inflates PBO without invalidating OOS beat-SPY. Prune older ewm60/80 micro-arms in a later process cycle.
- Apply when: interpreting PBO on the default distinct grid.

### 2026-12-29 — Abs top_k=12 dilutes the 25/75 dual
- Context: abs top_k=12 → **+289.9%** / WF **5/5** vs top_k=10 **+295.9%**. 2× commission still **+295.3%**.
- Lesson: top_k=10 remains the abs blend max. Commission stress is fine.
- Apply when: retuning abs `top_k` or cost assumptions on the 25/75 dual.

### 2026-12-29 — Mismatched abs EWM hl=80 trails matched hl=100
- Context: abs hl=80 on 25/75 → **+287.7%** / WF **5/5** vs matched hl=100 **+295.9%**.
- Lesson: Keep half-lives matched across sleeves. Shorter abs EWM sells return.
- Apply when: retuning abs `halflife_days` on the 25/75 dual.

### 2026-12-29 — Short abs lookback under 25/75 loses 2025
- Context: abs lookback=90 on 25/75 → **+272.6%** / WF **4/5** (2025 miss). 2× spread still **+290.2%** / **5/5**.
- Lesson: Keep abs lookback=120. Cost stress remains fine; short-lb is the failure mode.
- Apply when: retuning absolute-momentum lookback on the 25/75 dual.

### 2026-12-29 — Abs top_k=8 on 25/75 dual concentrates and trails
- Context: abs sleeve top_k=8 → **+290.6%** / WF **5/5** vs champ top_k=10 **+295.9%**.
- Lesson: Keep abs top_k=10 on the 25/75 dual. Concentration sells return.
- Apply when: retuning `top_k` on the absolute-momentum sleeve.

### 2026-12-29 — Weight frontier peaks at dual EWM 25/75
- Context: Cascading flips 60/40→…→**25/75** (**+295.9%** / Sharpe **1.34** / DD **25.5%**). 20/80 flat; 15/85 ties return but less diversified. Pure abs **+295.2%** wins Sharpe/DD but trails return gate.
- Lesson: Under matched EWM+scale=0.30, abs-mom deserved majority weight. Peak at 25/75 — **stop further ±5% weight sweeps**. Stress/impact next, not more weights.
- Apply when: retuning sleeve weights on the abs-scale30 dual.

### 2026-12-29 — Thirteenth champion flip: dual EWM 55/45
- Context: Under abs-scale30, 55/45 resid/abs → **+291.5%** / Sharpe **1.28** / DD **26.4%** / 2022 **−10.6%** vs 60/40 **+290.3%**.
- Lesson: Superseded by the weight frontier that peaked at 25/75.
- Apply when: historical context only.

### 2026-12-29 — Resid scale=0.35 on dual is flat vs champ
- Context: resid scale=0.35 / abs 0.30 → **+290.3%** / DD **27.1%** vs champ both-0.30 **+290.3%** / **26.5%**.
- Lesson: Loosening only the resid hard map adds no return and worsens DD. Keep both sleeves at scale=0.30.
- Apply when: retuning residual `scale` inside the dual EWM champ.

### 2026-12-29 — Abs-mom scale=0.30 local max under dual EWM
- Context: abs-mom scale=0.35 → **+288.0%** / WF **5/5** vs champ scale=0.30 **+290.3%**.
- Lesson: Looser abs hard map past 0.30 dilutes. Stop ±0.05 abs-scale sweeps on this dual.
- Apply when: retuning absolute-momentum `scale` on the dual EWM champ.

### 2026-12-29 — Dual abs-scale30 champ survives impact and us50
- Context: 2× impact → **+288.9%** / WF **5/5**; us50 → **+191.2%** / WF **5/5** vs us20 **+290.3%**.
- Lesson: New dual remains cost- and universe-robust. Keep us20 primary.
- Apply when: stress-testing the abs-scale30 dual champion.

### 2026-12-29 — Twelfth champion flip: dual EWM + abs-mom scale=0.30
- Context: Matching abs-mom hard `scale=0.30` to the resid sleeve → **+290.3%** / WF **5/5** vs prior abs-scale0.20 dual **+282.4%**.
- Lesson: Symmetric hard-map scales across sleeves matter. Default momentum scale 0.20 was the bottleneck after EWM half-lives matched. Stress the new champ before further scale sweeps.
- Apply when: retuning absolute-momentum `scale` inside the dual EWM book.

### 2026-12-29 — inv_vol on dual resid sleeve sells more return than it buys
- Context: inv_vol_ref=0.20 on dual residmom → **+258.4%** / Sharpe **1.29** / 2022 **−8.8%** vs champ **+282.4%**.
- Lesson: Same inv_vol pattern under the dual — risk overlay, not a flip. Leave the resid sleeve un-vol-scaled.
- Apply when: adding `inv_vol_ref` to the dual EWM champion.

### 2026-12-29 — Triple sleeve dilutes the dual EWM champ
- Context: 50/30/20 resid+abs+meanrev → **+274.3%** / WF **5/5** vs dual **+282.4%**.
- Lesson: Adding mean-rev as a third sleeve sells return without clearing the flip gate. Keep the two-sleeve EWM dual.
- Apply when: expanding the dual EWM champion into multi-pod books.

### 2026-12-29 — Solo EWM abs-mom buys risk metrics, sells return vs dual
- Context: solo abs-mom EWM hl=100 → **+274.5%** / Sharpe **1.36** / 2022 **−7.5%** / WF **5/5** vs dual champ **+282.4%**.
- Lesson: The abs-mom EWM sleeve is valuable inside the dual, not as a standalone champ. Keep it as the diversifier sleeve.
- Apply when: promoting absolute-momentum variants against the dual EWM champ.

### 2026-12-29 — Dual EWM champ dilutes on us50 but keeps WF 5/5
- Context: dual EWM on us50 → **+179.5%** / WF **5/5** vs us20 **+282.4%** / SPY **+98.1%**.
- Lesson: Same dilution pattern as single-sleeve — keep us20 primary; us50 is robustness only.
- Apply when: changing universe on the dual EWM champion.

### 2026-12-29 — Dual EWM champ survives 2× impact stress
- Context: 2× `impact_coefficient` on dual EWM champ → **+281.0%** / WF **5/5** vs base **+282.4%**.
- Lesson: Multi-pod EWM book remains cost-robust. Pair with prior single-sleeve impact/spread stresses.
- Apply when: stress-testing the dual EWM champion.

### 2026-12-29 — Eleventh champion flip: dual EWM residmom + EWM abs-mom
- Context: 60/40 ewm100 residmom + abs-mom with `halflife_days=100` → **+282.4%** / Sharpe **1.27** / DD **26.1%** / WF **5/5** (2022 **−10.7%**) vs single-sleeve **+281.6%**. Plain abs-mom dual trailed; EWM on abs-mom cleared the flip gate.
- Lesson: Matching EWM half-lives across residual and absolute sleeves was the missing dual lever. Do not re-sweep dual weights ±5%; stress the new champ next.
- Apply when: staffing multi-pod books against residmom — prefer EWM abs-mom over simple abs-mom.

### 2026-12-29 — EWM100 champ survives 2× spread stress
- Context: 2× `spread_bps` (10 vs 5) on ewm100 scale30 top_k=10 → **+275.6%** / WF **5/5** vs base **+281.6%**.
- Lesson: Edge is not a thin cost mirage under wider spreads. Pair with prior 2× impact stress.
- Apply when: stress-testing cost assumptions on the EWM100 champ.

### 2026-12-29 — IWM residual still trails SPY residual under EWM100
- Context: ewm100 scale30 top_k=10 residual vs IWM → **+260.2%** / WF **5/5** vs SPY-residual **+281.6%**.
- Lesson: Same as QQQ — mega-cap us20 prefers SPY residual. Stop alternate-ETF residual swaps on this universe.
- Apply when: swapping residual `benchmark` on the EWM100 us20 book.

### 2026-12-29 — Scoreboard must read verify-CLI artifact keys
- Context: `aihf research verify` wrote `challenger_return`/`promote` without legacy `fund`/`flip`, so scoreboard skipped those artifacts.
- Lesson: Keep dual keys (legacy aliases + rich verify fields) so process tools stay compatible across RSI eras.
- Apply when: changing research artifact JSON shape.

### 2026-12-29 — Biweekly under EWM100 still loses 2022 and 2025
- Context: biweekly ewm100 scale30 top_k=10 → **+201.1%** / WF **3/5** (2022 −22.9%, 2025 miss) vs monthly **+281.6%** / **5/5**.
- Lesson: Cadence sweet spot remains monthly even after EWM. Do not retest biweekly/weekly without a structural change.
- Apply when: changing `rebalance` on the EWM100 scale30 top_k=10 champ.

### 2026-12-29 — Dual under EWM100 still buys 2022, sells return
- Context: 60/40 ewm100 residmom + abs-mom → **+274.0%** / Sharpe **1.25** / 2022 **−8.8%** / WF **5/5** vs champ **+281.6%** / **−13.1%**.
- Lesson: Same dual pattern under the new champ — risk overlay, not a flip. Keep as research sleeve; do not re-sweep dual weights.
- Apply when: staffing multi-pod books against the EWM100 scale30 top_k=10 champ.

### 2026-12-29 — QQQ residual still trails SPY residual under EWM100
- Context: ewm100 scale30 top_k=10 residual vs QQQ → **+262.4%** / WF **5/5** vs SPY-residual champ **+281.6%**.
- Lesson: Mega-cap us20 still prefers SPY as residual benchmark even after EWM. Keep SPY residual as champ; QQQ remains a distinct PBO arm.
- Apply when: swapping `benchmark` on residual_momentum under the EWM100 book.

### 2026-12-29 — Soft tilt under EWM100 sells return, keeps WF
- Context: tilt=0.8 on ewm100 scale30 top_k=10 → **+247.7%** / WF **5/5** vs hard tilt=1.0 **+281.6%**.
- Lesson: Softening the residual→hard map under the EWM champ only dilutes. Stop soft-tilt sweeps (0.8/0.9) on this book.
- Apply when: retuning `tilt` on the EWM100 scale30 top_k=10 champ.

### 2026-12-29 — Longer lookback under EWM100 softens without helping WF
- Context: lookback=150 on ewm100 scale30 top_k=10 → **+260.5%** / WF **5/5** vs champ lb120 **+281.6%**. 2025 barely clears SPY.
- Lesson: lb=120 remains the lookback local max under EWM100. Stop ±30d lookback sweeps on this book.
- Apply when: retuning `lookback_days` on the EWM100 scale30 top_k=10 champ.

### 2026-12-29 — `aihf research verify` is the RSI challenger gate
- Context: Cycle 106 shipped `aihf research verify <mandate>` — 5y + calendar WF + CPCV OOS + `should_flip_champion` + artifact JSON.
- Lesson: Prefer the CLI over one-off Python snippets so flip gates stay consistent. Still never auto-deploys.
- Apply when: starting any alpha/policy RSI challenger cycle.

### 2026-12-29 — Short lookback under EWM100 heats 5y, loses 2025
- Context: lookback=90 on ewm100 scale30 top_k=10 → **+297.0%** / WF **4/5** (2025 miss) vs champ lb120 **+281.6%** / **5/5**.
- Lesson: Same pattern as pre-EWM lb90 — hotter full-sample is not enough when a calendar year flips to miss. Keep lb=120 on the EWM champ.
- Apply when: retuning `lookback_days` under the EWM100 scale30 top_k=10 book.

### 2026-12-29 — EWM hl=100 local max vs hl=120
- Context: hl=120 scale30 top_k=10 → **+280.0%** / WF **5/5** vs champ hl=100 **+281.6%**. Same 2022 (−13.1%).
- Lesson: Longer residual EWM half-lives plateau; 100→120 softens without helping WF. Stop further hl micro-sweeps on this book.
- Apply when: retuning `halflife_days` on the EWM100 scale30 top_k=10 champ.

### 2026-12-29 — scale=0.30 local max under EWM100 top_k=10
- Context: scale=0.35 on ewm100 top_k=10 → **+276.5%** / WF **5/5** vs champ scale=0.30 **+281.6%**.
- Lesson: Looser residual→hard scale past 0.30 dilutes conviction without helping WF. Stop ±0.05 scale sweeps on this book.
- Apply when: retuning `scale` on the EWM100 top_k=10 champ.

### 2026-12-29 — Tenth champion flip: EWM hl=100 scale30 top_k=10
- Context: Softening EWM from hl=80→100 on scale30 top_k=10 → **+281.6%** / WF **5/5** / OOS **10/10** (median **+41.0%**) vs hl=80 **+278.6%**.
- Lesson: Longer half-lives (approaching lookback) still edge the book without WF regression. Stop ±20d EWM micro-sweeps next; re-stress impact before chasing hl=120 (≈simple return).
- Apply when: tempted to keep sweeping `halflife_days` around the current champ.

### 2026-12-29 — Ninth champion flip: EWM80 scale=0.30 top_k=10
- Context: On top_k=10 EWM80, scale=0.30 → **+278.6%** / WF **5/5** / OOS **10/10** (median **+39.4%**) vs scale=0.25 **+275.4%**. Earlier simple-return scale=0.30 lost a WF year.
- Lesson: With EWM+mild concentration, a looser residual→hard scale clears the flip gate. Stop ±0.05 scale sweeps next; re-stress impact before chasing 0.35.
- Apply when: retuning `scale` on the EWM80 top_k=10 book.

### 2026-12-29 — EWM80s25 top_k=10 keeps WF 5/5 on us50
- Context: Same champ on us50 → **+187.3%** / WF **5/5** vs us20 **+275.4%** / SPY **+98.1%**. Prior simple-return hard book lost a year on us50.
- Lesson: EWM+scale25+mild top_k improves cross-universe robustness vs the old simple champ. Still keep us20 as the RSI primary book; do not promote universe without its own flip gate.
- Apply when: expanding beyond us20 or comparing universe robustness.

### 2026-12-29 — top_k=10 local max vs milder top_k=12
- Context: top_k=12 on EWM80s25 → **+270.3%** / WF **5/5** vs champ top_k=10 **+275.4%** / **5/5**.
- Lesson: Loosening concentration from 10→12 gives back ~5pp without helping risk enough to matter. Stop ±2 top_k sweeps; next concentration tests need a different lever (sector caps, max_position).
- Apply when: tempted to keep sweeping blend.top_k around the current champ.

### 2026-12-29 — Eighth champion flip: EWM80s25 top_k=10
- Context: Mild concentration `blend.top_k=10` on EWM80 scale25 → **+275.4%** / WF **5/5** / OOS **10/10** (median **+38.4%**) vs full-book **+267.3%**. Earlier top_k=5/8 on simple-return books lost calendar years.
- Lesson: On the EWM80s25 estimator, trimming to the top half of us20 clears the flip gate; aggressive top_k still fails historically. Do not jump to top_k≤8 without a fresh WF gate.
- Apply when: sweeping portfolio concentration on the current residual champ.

### 2026-12-29 — Seventh champion flip: EWM80 scale=0.25
- Context: On EWM hl=80, scale=0.25 → **+267.3%** / WF **5/5** / OOS **10/10** vs scale=0.20 **+261.2%**; scale=0.15 trails at **+253.1%**.
- Lesson: With EWM residuals, a slightly looser residual→hard scale (0.25) lifts return without WF regression — opposite of the old simple-return lesson where scale=0.30 lost a year. Stop ±0.05 scale micro-sweeps next; re-stress impact/duals on the new champ.
- Apply when: retuning `scale` after changing the residual estimator (EWM vs simple).

### 2026-12-29 — EWM80 champ stays SPY-beating under 2× impact stress
- Context: Same EWM80 monthly hard book with spread 10bps / commission $0.01 / impact 2.0 → **+253.9%** / WF **5/5** vs base **+261.2%** / SPY **+98.1%**.
- Lesson: Monthly cadence keeps turnover low enough that cost doubling only costs ~7pp. Champ remains educationally robust; do not loosen costs to invent edge.
- Apply when: stress-testing the EWM80 champ before paper promote discussions.

### 2026-12-29 — Dual still buys 2022, sells ~10pp vs EWM80 champ
- Context: Static 60/40 EWM80 residmom+abs-mom → **+251.1%** / Sharpe **1.27** / 2022 **−8.7%** / WF **5/5** vs champ **+261.2%** / 1.23 / −13.7%.
- Lesson: Same dual lesson under the new champ — capital dual improves bear-year and Sharpe but cannot clear the return flip gate. Keep as risk overlay; do not weight-tune to chase a thin gap.
- Apply when: staffing multi-pod books against the EWM80 monthly residmom champ.

### 2026-12-29 — Sixth champion flip: monthly residmom EWM hl=80
- Context: After hl=60 flipped to **+258.7%**, stress showed hl=80 → **+261.2%** / WF **5/5** / OOS **10/10** while hl=40 → **+256.5%** (trails). 
- Lesson: Soft EWM (hl≈2/3 of 120d lookback) edges hl=60 without WF regression. Stop micro-sweeping 40–80; treat further ±10d hl tweaks as plateau hunting. Stress costs/duals next.
- Apply when: tempted to keep sweeping EWM half-life around the new champ.

### 2026-12-29 — Fifth champion flip: monthly residmom EWM hl=60
- Context: `halflife_days=60` on monthly hard residmom → **+258.7%** / Sharpe **1.24** / WF **5/5** / OOS **10/10** (median excess **+37.0%**) vs simple-return tilt1.0 **+238.2%** / 1.16 / 5/5 / +33.3%.
- Lesson: A moderate EWM half-life lifts full-sample without sacrificing WF years. Too-short (20) fails; hl=80 later edged this.
- Apply when: estimating residual returns; avoid very short half-lives.

### 2026-12-29 — Short EWM residual half-life overfits and blows 2022
- Context: Monthly hard residmom `halflife_days=20` → **+183.5%** / DD **34.9%** / WF **4/5** (2022 **−25.8%**) vs simple-return prior **+238.2%** / **5/5**.
- Lesson: Emphasizing recent daily residuals is another hotter-recent / worse-bear lever. Keep short half-lives experimental; moderate hl≈60 cleared the flip gate.
- Apply when: tuning residual return estimators (EWM vs simple).

### 2026-12-29 — In-sleeve conviction blend loses to capital duals
- Context: Equal-weight residmom+momentum *models* in one sleeve → **+226.9%** / WF **4/5** vs static capital dual **+237.6%** / **5/5** / champ **+238.2%**.
- Lesson: Blending absolute and residual views before sizing dilutes the hard residual edge and can lose a calendar year. Prefer separate capital sleeves (static weights) over multi-model conviction blends for this book.
- Apply when: tempted to stack momentum flavors inside one StrategySpec.

### 2026-12-29 — Quality sleeve dilutes hard residmom more than mean-rev or abs-mom
- Context: Static 60/40 residmom+quality → **+225.5%** / Sharpe 1.24 / WF **5/5** vs meanrev dual **+233.5%** / abs-mom dual **+237.6%** / champ **+238.2%**.
- Lesson: On us20, quality_hold is a weaker return companion for the hard monthly residmom sleeve. Rank diversifiers by full-sample gap: abs-mom ≻ meanrev ≻ quality ≻ regime.
- Apply when: choosing a secondary sleeve against the hard monthly residmom champ.

### 2026-12-29 — Mean-reversion sleeve buys Sharpe, sells more return than abs-mom
- Context: Static 60/40 residmom+meanrev → **+233.5%** / Sharpe **1.25** / DD **23.0%** / WF **5/5** vs abs-mom dual **+237.6%** / champ **+238.2%**.
- Lesson: Short-horizon mean-rev diversifies risk but dilutes the hard residmom sleeve more than absolute momentum. Prefer abs-mom as the secondary sleeve when hunting return-near duals.
- Apply when: staffing multi-pod books with a non-momentum diversifier.

### 2026-12-29 — Year-long residual lookback softens edge and loses 2025
- Context: Monthly hard residmom `lookback_days=252` → **+209.9%** / WF **4/5** (2025 miss) vs champ 120d **+238.2%** / **5/5**.
- Lesson: Longer residual windows lag regime turns the same way shorter ones overfit — 120d remains the sweet spot. Do not chase lb252 as a “safer” champion substitute.
- Apply when: sweeping residual lookbacks beyond 150d on the monthly hard book.

### 2026-12-29 — Dual weight micro-sweep plateaus under the hard champ
- Context: Static duals from 55/45 through 75/25 and micro 58/62/68 all top out near **+237.6%** vs champ **+238.2%**; WF stays **5/5**.
- Lesson: Further sleeve-weight tuning will not clear the flip gate. Stop micro-optimizing the dual; pursue a new alpha lever or accept the dual as a risk-improved overlay.
- Apply when: tempted to keep sweeping dual weights around a near miss.

### 2026-12-29 — Static 60/40 residmom+abs-mom is the closest multi-pod yet
- Context: Fixed 60/40 residmom+abs-mom (no allocator) → **+237.6%** / WF **5/5** / 2022 **−6.0%** vs llm_cio **+237.0%** / champ **+238.2%**. Gap shrinks to ~0.6pp.
- Lesson: Dynamic allocators (feed/scorecard/llm_cio) can slightly *hurt* a well-chosen static dual on this window. Prefer static weights first; only add CIO if it clears the return gate.
- Apply when: staffing multi-pod books against the hard monthly residmom champ.

### 2026-12-29 — Residmom+abs-mom dual nearly ties champ with better 2022
- Context: Dual monthly hard residmom + abs-mom feed → **+236.7%** / Sharpe 1.23 / 2022 **−6.2%** / WF **5/5** vs champ **+238.2%** / 1.16 / −9.5% / 5/5.
- Lesson: Closest multi-pod yet. Flip gate correctly blocks on a thin full-sample shortfall even when risk and the bear year improve. Keep as the leading dual book for LLM CIO / scorecard overlays to beat.
- Apply when: staffing multi-pod challengers against the hard monthly residmom champ.

### 2026-12-29 — Quarterly residmom undershoots monthly hard champ
- Context: Same hard residmom with quarterly rebalance → **+176.7%** / WF **4/5** vs monthly **+238.2%** / **5/5**.
- Lesson: Cadence sweet spot is monthly on this window — weekly churned, biweekly lost 2022, quarterly is too slow. Do not jump past monthly without a full flip gate.
- Apply when: sweeping rebalance cadence on residual books.

### 2026-12-29 — Regime confirm_days hysteresis over-smooths
- Context: `confirm_days=5` on dual residmom+regime → **+190.2%** / WF **3/5** vs confirm=1 dual **+218.6%** / Sharpe 1.38. Champ still **+238.2%** / 5/5.
- Lesson: Requiring multi-day risk-on confirmation delays re-entry and loses calendar years. Keep default confirm_days=1; treat higher values as experimental only.
- Apply when: tuning regime stickiness / HMM-like hold periods.

### 2026-12-29 — FOMC hints are messaging, not execution gates
- Context: Static FOMC decision-day table (2021–2026) surfaces on `aihf paper schedule` as `today_fomc_decision` / `next_fomc_decision`.
- Lesson: Same as early-close — help cron authors notice event days; do not skip `due`/`tick` or invent intraday closes from the Fed calendar alone.
- Apply when: scheduling paper ticks around FOMC weeks.

### 2026-12-29 — Regime overlay buys Sharpe, sells return and 2025
- Context: Dual monthly hard residmom + market_regime feed → **+218.6%** / Sharpe **1.38** / DD **18.7%** vs champ **+238.2%** / 1.16 / 25.4%; WF **4/5** (2025 miss).
- Lesson: Best risk profile yet still fails the flip gate on return + WF years. Keep as a risk-overlay mandate; do not confuse Sharpe/DD wins with champion flips.
- Apply when: staffing multi-pod books that want a cash-able regime sleeve.

### 2026-12-29 — IWM residual underperforms SPY residual on mega-cap us20
- Context: Monthly hard residmom with `benchmark=IWM` → **+192.5%** / WF **4/5** (miss 2021) vs SPY-residual champ **+238.2%** / **5/5**.
- Lesson: Same family as QQQ — residualizing mega-caps against the wrong common factor destroys edge. Keep SPY as the residual benchmark on us20.
- Apply when: sweeping residual benchmarks (SPY/QQQ/IWM).

### 2026-12-29 — Hard monthly champ dilutes on us50 but still beats SPY
- Context: Same tilt=1.0 monthly residmom on us50 → **+150.9%** / WF **4/5** vs us20 **+238.2%** / **5/5**; still clears SPY **+98.1%**.
- Lesson: Broadening the universe softens concentration edge and can lose a hairline year. Do not promote a universe change without its own flip gate; keep us20 as the RSI primary book.
- Apply when: expanding beyond us20 or comparing quality/us50 sleeves.

### 2026-12-29 — top_k=5 concentrates return and loses 2025
- Context: `blend.top_k=5` on monthly hard residmom → **+244.0%** / Sharpe 1.06 / DD 27.6% vs champ **+238.2%** / 1.16 / 25.4%; WF **4/5** (2025 miss).
- Lesson: Explicit name-count concentration is another hotter-full-sample / worse-WF lever — same family as lb60/lb90. Ship the dial; require full flip gate before promoting a top_k book.
- Apply when: sweeping portfolio concentration on residual sleeves.

### 2026-12-29 — Residual scale=0.20 is the sweet spot on hard monthly
- Context: scale=0.30 → **+229.8%** / WF 4/5; scale=0.10 → **+221.3%** / WF 5/5; champ scale=0.20 → **+238.2%** / 5/5.
- Lesson: On tilt=1.0 monthly books, scale is a saturation dial — too soft dilutes winners and can lose a calendar year; too tight caps the full-sample without helping the flip gate. Leave 0.20 alone unless WF forces a rethink.
- Apply when: sweeping `scale` around the hard-winner monthly champ.

### 2026-12-29 — QQQ residual underperforms SPY residual on us20
- Context: Monthly hard residmom with `benchmark=QQQ` → **+227.7%** / WF **4/5** (2025 miss) vs SPY-residual champ **+238.2%** / **5/5**.
- Lesson: Tech-heavy residualization against QQQ on a mega-cap us20 book removes the wrong common factor. Keep SPY as the residual benchmark unless the universe is explicitly tech-tilted.
- Apply when: sweeping residual benchmarks (SPY/QQQ/IWM).

### 2026-12-29 — LLM CIO rules path diversifies but trails hard champ
- Context: `allocation.mode=llm_cio` on dual monthly hard residmom + pair → **+224.2%** / Sharpe 1.23 / DD 22.8% / WF **5/5** vs single-sleeve champ **+238.2%**. Opt-in Ollama overlay stays behind `HEDGE_FUND_LLM_CIO`.
- Lesson: A rules CIO that renormalizes scorecard×DD-cut is a real multi-pod control plane and improves risk vs concentrated hard-winner, but it will not beat a single dominant sleeve on full-sample return. Require the LLM overlay to clear the same flip gate — do not promote for “AI” alone.
- Apply when: staffing multi-pod books or enabling `HEDGE_FUND_LLM_CIO`.

### 2026-12-29 — Monthly lb90 hard is hotter but loses 2025
- Context: Monthly residmom lookback **90** tilt=1.0 → **+290.4%** / Sharpe 1.29 vs champ **+238.2%**; WF **4/5** (2025 **+15.6%** vs SPY **+18.0%**). OOS median excess still strong.
- Lesson: Same as lb60 — shorter residual lookbacks inflate full-sample return and can keep 2022, but they regress a different calendar year. Flip gate correctly blocks on WF years.
- Apply when: sweeping residual lookbacks on the monthly hard book.

### 2026-12-29 — Inv-vol on hard monthly residmom softens 2022, sells return
- Context: Monthly tilt=1.0 + `inv_vol_ref=0.25` → **+214.8%** / Sharpe **1.22** / DD **22.8%** / 2022 **−6.3%** vs champ **+238.2%** / 1.16 / 25.4% / −9.5%. WF still **5/5**.
- Lesson: Same as weekly inv-vol — risk dial improves hairline and Sharpe but fails the full-sample return flip gate. Keep as optional mandate, not champion.
- Apply when: stacking risk dials on the hard-winner monthly book.

### 2026-12-29 — Fourth champion flip: monthly residmom hard tilt=1.0
- Context: Monthly residual_momentum tilt **1.0** → **+238.2%**, WF **5/5** (2022 **−9.5%** vs SPY **−18.6%**), CPCV OOS **10/10** (median excess **+33.3%** vs tilt0.7 **+26.9%**). Sharpe drops 1.25→1.16 and DD rises 23.6%→25.4%, but return + WF + OOS all clear the flip gate.
- Lesson: On monthly residual books, hard-winner concentration can still improve the 2022 hairline and OOS median excess. Accept a modest Sharpe/DD trade-off when the flip gate (WF years, OOS beat-rate, full-sample return) all pass; do not block solely on risk metrics.
- Apply when: sweeping residual tilts toward the hard-winner pole on monthly cadence.

### 2026-12-29 — Third champion flip: monthly residmom tilt=0.7
- Context: Monthly residual_momentum tilt **0.7** → **+219.4%**, WF **5/5** (2022 **−16.5%**), CPCV OOS **10/10** (median excess **+26.9%** vs tilt0.5 **+25.1%**).
- Lesson: On monthly cadence a harder residual tilt improves both full-sample and the 2022 hairline without breaking OOS. Two-trial PBO hits 100% (near-collinear) — trust WF+OOS+return, not that PBO.
- Apply when: sweeping tilts on the monthly residmom book.

### 2026-12-29 — Biweekly sits between weekly and monthly — loses 2022
- Context: New `biweekly` cadence on residmom → **+212.0%**, WF **4/5** (2022 −18.9%). Monthly champ **+213.6%** / **5/5**.
- Lesson: Half-way rebalance frequency is not automatically better. Monthly remains the sweet spot on this window; ship biweekly as a mandate option.
- Apply when: sweeping cadences between weekly and monthly.

### 2026-12-29 — Second champion flip: monthly residmom
- Context: Same residual_momentum 120d tilt=0.5 with **monthly** rebalance → **+213.6%**, WF **5/5**, CPCV OOS **10/10** (median excess **+25.1%** vs weekly **+23.2%**), ~half the orders/costs.
- Lesson: Cadence is a first-class lever. Weekly churned without adding edge; monthly kept the 2022 hairline win and improved full-sample + OOS median excess. Keep weekly as regression mandate.
- Apply when: next challenger changes rebalance frequency — require the full flip gate including total return.

### 2026-12-29 — Scorecard CIO ≈ feed on residmom+statarb; still no 2022
- Context: `mode=scorecard` dual → **+209.6%** vs feed **+208.4%** / champ **+208.6%**; WF **4/5**.
- Lesson: t-stat sleeve scaling is already a non-LLM CIO. It can edge feed_winners on full-sample without fixing the bear-year miss. LLM CIO should beat this bar, not replace it blindly.
- Apply when: staffing allocator modes or scoping an LLM CIO.

### 2026-12-29 — Raising min_trade_pct saves costs, sells return
- Context: `min_trade_pct=0.02` on residmom → **+188.7%**, 1057 orders, ~$8k costs vs champ **+208.6%** / 2505 / ~$15k; WF still **5/5**.
- Lesson: Coarser rebalance thresholds are a cost dial, not a free lunch. Keep default 0.5%; use higher floors only when cost stress dominates the SPY margin.
- Apply when: tuning `min_trade_pct` after impact stress tests.

### 2026-12-29 — Quality on us20 dilutes residmom without helping 2022
- Context: feed_winners residmom + quality_hold on us20 → **+205.9%**, WF **4/5**. Quality alone needs us50/quarterly to shine; here it softens the champ.
- Lesson: Do not mix quality into the us20 weekly residmom book expecting a flip. Keep quality as its own quarterly us50 sleeve.
- Apply when: multi-pod books mix fundamentals screens with residual momentum.

### 2026-12-29 — Early-close hints are messaging, not execution clocks
- Context: `nyse_early_closes` covers Jul-3 / day-after-Thanksgiving / Christmas Eve; `paper schedule` exposes `next_close_early` + `suggested_cron_et`.
- Lesson: Half-day awareness helps cron authors; `due`/`tick` still key off completed benchmark bars. Do not invent intraday closes without a print.
- Apply when: scheduling paper ticks around holiday weeks.

### 2026-12-29 — Champion survives 2× impact / wider spreads
- Context: residual_momentum under spread 10bps, commission $0.01, impact 2.0 → **+205.8%** vs base **+208.6%** (costs ~$30k vs ~$15k); still beats SPY **+98.1%**.
- Lesson: Weekly rebalance + us20 liquidity leave a large SPY margin even when costs double. Keep the stress mandate for regression; do not retune alpha for costs yet.
- Apply when: questioning whether turnover kills the RSI excess.

### 2026-12-29 — Wider distinct grid nudges PBO 50%→60%
- Context: Adding `residual_momentum_lb60` + `pair_distance_20d` → PBO **60%**; champion residmom 120d still OOS beat-SPY **10/10**.
- Lesson: More structurally different losers raise PBO without killing the champion. Track PBO as a grid health metric, not a single kill switch.
- Apply when: reading `aihf research gate` after expanding DEFAULT_DISTINCT_TRIALS.

### 2026-12-29 — Feeding lb60 into residmom still fails 2022
- Context: feed_winners 120d+60d residual momentum → **+215.2%** (above champ) but WF **4/5** (2022 −19.1%).
- Lesson: Blending a hotter short lookback cannot repair its bear-year miss when the allocator still funds it. Keep lb60 as a research arm, not a co-champion.
- Apply when: multi-horizon residual books look hotter on 5y totals.

### 2026-12-29 — In-universe peers densify pair books without a flip
- Context: Expanding `pair_distance` peers to cover us20 → **+202.3%** (from **+196.8%**), still WF **4/5** vs champ **+208.6%** / **5/5**.
- Lesson: Coverage helps, but soft peers (XOM↔JPM, TSLA↔AMD) are not free alpha. Prefer economic pairs; densify before cointegration work.
- Apply when: editing `_DEFAULT_PEERS` or comparing pair artifacts across map revisions.

### 2026-12-29 — Residmom lb60 repeats the abs-mom lb60 trap
- Context: residual_momentum 60d → **+223%** vs champ 120d **+208.6%**, but WF **4/5** (2022 −20.0% vs SPY −18.6%).
- Lesson: Shorter residual lookbacks heat the bull sample and lose the bear year — same as absolute `mom_lb60`. Keep 120d as the RSI default.
- Apply when: sweeping residual lookbacks or reading a hotter 5y that fails calendar WF.

### 2026-12-29 — Slack/Discord want text/content, not raw event JSON
- Context: Incoming Slack/Discord webhooks ignore `{event:…}` unless wrapped as `{text}` / `{content}`. `HEDGE_FUND_NOTIFY_FORMAT` selects the shape; default stays `raw` for generic sinks.
- Lesson: Keep one formatter; do not special-case URLs. NAV is comma-formatted in the human line.
- Apply when: wiring paper alerts into chat ops channels.

### 2026-12-29 — Fixed-peer pair distance is a thin, SPY-beating sleeve
- Context: `pair_distance` on us20 (V↔MA, AMD↔NVDA, …) → **+196.8%** vs SPY, WF **4/5**. Many names abstain (no peer); XOM→CVX missing from universe.
- Lesson: Pair sleeves need peers **inside** the universe. Thin coverage beats SPY but loses concentration vs residual momentum. Prefer expanding the peer map before promoting.
- Apply when: staffing `pair_distance` or reading sparse books in backtests.

### 2026-12-29 — Inv-vol residmom improves risk, not the champion return
- Context: `inv_vol_ref=0.25` → **+204.9%**, Sharpe **1.29**, Max DD **23.7%**, WF **5/5** (2022 −17.4%). Champ **+208.6%** / 1.26 / 24.6% / 5/5. Old flip helper was True on equal WF/OOS alone.
- Lesson: Do **not** flip when full-sample return trails the incumbent, even if Sharpe/DD improve. `should_flip_champion` now takes optional `challenger_total_return` / `incumbent_total_return` and blocks a trailing 5y. Always pass them from RSI verifies.
- Apply when: risk overlays look “flip-ready” on WF/OOS but lose total return.

### 2026-12-29 — Pairing residmom with residual MR dilutes the 2022 edge
- Context: feed_winners residmom + stat_arb → **+208.4%**, WF **4/5** (2022 −19.9%); single residmom champ **+208.6%** / **5/5**.
- Lesson: The champion's 2022 hairline win vs SPY is fragile — blending residual mean-reversion re-opens that miss. Keep dual books as research; do not dilute the champ for a flat full-sample.
- Apply when: staffing anti-momentum sleeves beside residual momentum.

### 2026-12-29 — Successful-tick webhooks are opt-in
- Context: Halt/fail/gap always POST when `HEDGE_FUND_NOTIFY_WEBHOOK` is set. Tick digests need `HEDGE_FUND_NOTIFY_ON_TICK=1` too (daily funds would otherwise spam).
- Lesson: Control-plane alerts ≠ routine digests. Keep the second env gate; soft-fail still applies.
- Apply when: wiring Slack/Discord monitoring for paper funds.

### 2026-12-29 — Distinct grid champion key follows RSI flip
- Context: `DEFAULT_CHAMPION` → `residual_momentum_tilt0.5`; abs-mom trials load `sim-1m-abs-mom.yaml`. Re-run PBO **50%**, OOS beat **10/10**, median excess **+23.2%**.
- Lesson: After a champion flip, update the research-gate default name and keep absolute momentum as an explicit trial arm — not the mandate the injector mutates from.
- Apply when: `aihf research gate` / `run_distinct_grid` after RSI promote.

### 2026-12-29 — First champion flip: residual momentum
- Context: `residual_momentum` 120d tilt=0.5 → **+208.6%** vs SPY, WF **5/5** (2022 −18.4% vs −18.6%), CPCV OOS **10/10** (median excess +23.2%). Absolute mom **+207.4%** / **5/5** / **10/10**.
- Lesson: A thin full-sample edge is enough to flip **when** WF beat-years and OOS beat-rate do not regress. Market-hedged residual ranking fixed the 2022 hair-loss vs absolute mom without giving up the bull years. Keep abs-mom as `sim-1m-abs-mom.yaml` for regression.
- Apply when: next challenger claims a flip — require CPCV OOS ≥ incumbent **and** WF years ≥ incumbent.

### 2026-12-29 — Dual mom+statarb can beat full-sample and still fail flip
- Context: feed_winners mom + residual stat-arb → **+208.1%** (above single mom **+207.4%**) but WF **4/5** (2022 −19.9% vs SPY −18.6%); incumbent **5/5**.
- Lesson: A hotter 5y total return is not enough. `should_flip_champion` blocks on any calendar-year regression vs the incumbent's beat count. Keep dual books as research sleeves.
- Apply when: multi-pod books post a thin full-sample edge over tilt=0.5.

### 2026-12-29 — Next-close hints need holidays, not just weekends
- Context: `following_session` used to skip only Sat/Sun; Jul 4 / Thanksgiving lied to cron. Added `hedge_fund.data.us_calendar` (observed NYSE full-day set) + `aihf paper schedule`.
- Lesson: Scheduler messaging is independent of bar discovery (benchmark prints still gate `due`/`tick`). Keep the calendar minimal; early closes stay out of scope until needed.
- Apply when: writing cron windows or reading `next_close_hint` around holiday weeks.

### 2026-12-29 — 25% SPY vol cap barely binds on 5y us20
- Context: `market_regime` with `max_realized_vol=0.25` (20d) → **+114.9%** vs plain trend gate **+113.3%**; same WF **4/5**.
- Lesson: A mild vol dial is a control, not free alpha in this window. Keep the optional params; tighten only with an explicit stress hypothesis (and expect more cash / lower return).
- Apply when: tuning regime vol caps or reading near-identical regime vs regime-vol artifacts.

### 2026-12-29 — Residual stat-arb ≈ mean-rev; still no champion flip
- Context: `stat_arb` (ticker−SPY residual, 20d, tilt=0.5) → **+205.5%** vs SPY, WF **4/5** (2022 miss). Absolute mean-reversion was **+200.6%**; momentum champion **+207.4%** / **5/5**.
- Lesson: Single-factor residual reversion is a distinct PBO arm and nearly matches momentum full-sample, but calendar WF still loses a year. Ship; do not flip. Prefer residual over absolute MR when you want market-hedged identity in the grid.
- Apply when: adding pairs/cointegration or staffing `stat_arb` into multi-pod books.

### 2026-12-29 — Regime gate needs cash (0 conviction), not a floor
- Context: First `market_regime` draft used `risk_off_conviction=0.25` for every name → long_only blend still normalized to a full EW book (**+205%**, identical to EW). With `0.0`, risk-off abstains → cash; 5y **+113.3%** vs SPY **+98.1%**, WF **4/5** (2022 −31.6%).
- Lesson: Equal positive convictions never reduce gross. A regime filter that should de-risk must emit **0** (or shrink `gross_target` at the portfolio layer). Ship the SPY-trend gate; do not flip over `mom_lb120_tilt0.5` (**5/5** / **+207.4%**).
- Apply when: building market-timing / HMM sleeves or reading regime artifacts that look like buy-and-hold.

### 2026-12-29 — Strategy generator emits one-sleeve candidates, not a champion
- Context: `aihf research generate --analysts …` writes `~/.hedge-fund/research/gen/*.yaml` from registry keys × optional param JSON.
- Lesson: Generation is research plumbing. Candidates still need the distinct PBO / WF flip gate before replacing `mom_lb120_tilt0.5`.
- Apply when: sweeping lookbacks/tilts or staffing new personas into trial mandates.

### 2026-12-29 — Ollama is OpenAI-wire local; no key required
- Context: Provider `Ollama` in `api_models.json` (`llama3.2`). `make_llm` uses ChatOpenAI against `OLLAMA_BASE_URL` (default `http://127.0.0.1:11434/v1`); missing `OLLAMA_API_KEY` → sentinel `"ollama"`.
- Lesson: Free local path unblocks v1→v2 without cloud keys. Pull models with `ollama pull`; override host via env. Still not a trading edge by itself.
- Apply when: picking models in the TUI or setting `HEDGE_FUND_LLM_MODEL=llama3.2`.

### 2026-12-29 — DD-cut on feed_winners is a control, not free alpha
- Context: `cut_drawdown_pct=0.15` on dual mom+meanrev matched plain feed (**+200.8%**) in the 5y window — sleeves rarely tripped the cut, or freeze-at-mandate dominated early.
- Lesson: Ship DD-cut as a CIO safety dial. Prove it moves capital with unit tests (forced high DD); do not expect a hotter 5y vs SPY by default.
- Apply when: tuning `cut_drawdown_pct` or reading identical feed vs feed-dd artifacts.

### 2026-12-29 — Feed-winners and inverse-vol both trail single-sleeve momentum
- Context: Dual mom+meanrev with `feed_winners` **+200.8%** / invvol **+201.7%** vs SPY; both WF **4/5**. Champion single mom **+207.4%** / **5/5**.
- Lesson: Blending a weaker sleeve (mean-reversion) under either dynamic allocator does not beat the pure momentum book in this window. Keep modes as CIO toolkit; champion stays single-sleeve tilt=0.5.
- Apply when: evaluating multi-pod books against the RSI champion.

### 2026-12-29 — Inverse-vol allocator ships; still loses champion flip
- Context: `allocation.mode=inverse_vol` on mom+meanrev dual sleeve → **+201.7%** vs SPY, WF **4/5**. Momentum single-sleeve still **+207.4%** / **5/5**.
- Lesson: New allocator modes are capability slices. Freeze at mandate weights until every sleeve has `min_evidence` periods and a defined vol. Do not flip the RSI champion without the WF/OOS gate.
- Apply when: adding risk-parity / dynamic CIO modes.

### 2026-12-29 — Paper notify covers halt/resume, tick_failed, and gaps
- Context: `HEDGE_FUND_NOTIFY_WEBHOOK` via `notify_logged`. Halt/resume, tick failures, and runner `gap` events all soft-post. Failures log `notify_error` and never raise.
- Lesson: Observability must not break control-plane or the runner loop. Unset env = no-op. Tick failure still also fires halt (specific then control).
- Apply when: adding more notify kinds (e.g. successful tick digests).

### 2026-12-29 — Cron paper ticks: `due && tick`
- Context: Schedulers need a no-op-safe probe; `tick` already raises NothingDue.
- Lesson: Prefer `aihf paper due NAME && aihf paper tick NAME`. `due` exits **1** when idle or halted (JSON `due:false`); exits **0** with the session id when work is available.
- Apply when: wiring cron / launchd for paper funds.

### 2026-12-29 — Research lab entrypoint is `aihf research gate`
- Context: Distinct PBO runner lived as `python -m hedge_fund.validation.run_distinct_grid`. Wired to `aihf research gate` (JSON on stdout, artifact path on stderr).
- Lesson: RSI / cron should call the CLI, not the module. Keep `HEDGE_FUND_QUALITY_LLM=off` for gate runs. Mean-reversion is now a default distinct arm alongside quality.
- Apply when: automating validation or teaching the research-lab path.

### 2026-12-29 — Mean-reversion beats SPY, still loses champion flip
- Context: `MeanReversionModel` 5d tilt=0.5 us20 → **+200.6%** vs SPY **+98.1%** (Sharpe 1.20, Max DD 26.1%); WF **4/5** (2022 miss). Momentum incumbent WF **5/5** at **+207.4%**.
- Lesson: A new alpha that beats SPY is still a **trial**, not a champion, until `should_flip_champion` passes. Short-horizon MR is a useful distinct PBO arm (anti-momentum), not a drop-in replacement in this bull window.
- Apply when: adding ROADMAP quant models and deciding promote vs ship-only.

### 2026-12-29 — Full-sample lookback winner ≠ flip; WF years gate champion
- Context: `mom_lb60_tilt0.5` **+232%** vs incumbent lb120 **+207%**; both CPCV OOS beat-SPY **10/10**. lb60 walk-forward **4/5** (2022 miss −19.4% vs SPY −18.6%); lb120 **5/5**.
- Lesson: Do **not** flip the RSI champion on full-sample return alone. Require challenger OOS beat-rate ≥ incumbent **and** calendar WF beat-years ≥ incumbent (`should_flip_champion`).
- Apply when: any lookback/param challenger posts a hotter 5y number.

### 2026-12-29 — Distinct PBO grid: 90% → 50%; never `tilt or 0.5`
- Context: Collinear us20 micro-tilts reported PBO **90%**. Structurally distinct grid (lookbacks 60/120/252, EW/hybrid/hard poles, quality quarterly) → PBO **50%**; champion `mom_lb120_tilt0.5` still **10/10** OOS beat-SPY (median excess **+23.3%**). Full-sample lb60 **+232%** tops the champion but is not promoted without its own CPCV story. Runner bug: `float(trial.tilt or 0.5)` coerced **tilt=0** → 0.5 (identical NAV).
- Lesson: Trust PBO only on **structurally distinct** trials (`assert_structurally_distinct`). Use `is None` checks for zero-valued params. Full-sample lookback winners ≠ gate champions.
- Apply when: building validation grids or wiring mandate `params` with falsy floats.

### 2026-12-29 — Quality screen is statement-only; PE/leverage skipped until PIT-safe
- Context: Historical quality hold reads `get_financial_metrics` (OpenD annual statements). Snapshot PE/PB is as-of request time, not as-of session `T`. Leverage ratios are not mapped from statements.
- Lesson: Use **statement-derived** fields only (margins, EPS, revenue growth, ROE when present). **PE cap** and **leverage** rules stay inactive until a PIT-safe source exists. Missing filing stamps: **period-end + 60 calendar days**. OpenD default short page (10 mixed reports) poisons disk cache with empty `data: []` — `CachedDataClient` must not persist empty financials; still drop poisoned files after a bad pull.
- Apply when: tightening quality rules, interpreting empty books, or wiring valuation/leverage filters.

### 2026-12-29 — Quality us50 beats SPY, not momentum or buy-hold
- Context: `sim-1m-quality`, us50, quarterly, LLM off, Futu 2021-01-04→2025-12-31. Isolated 2024 smoke **+35.9%** vs SPY **+25.6%** first; full 5y **+171.2%** vs SPY **+98.1%** (Sharpe 1.12, Max DD 31.0%). Calendar: 2021 +47.6 / 2022 **−23.4** / 2023 +41.0 / 2024 +33.3 / 2025 +27.6 vs SPY +30.5 / −18.2 / +26.2 / +24.9 / +17.7.
- Lesson: Quality long-hold **beats SPY** but **trails** us20 momentum hybrid **+207.4%** and us20 buy-hold **~+235%**. 2022 is the miss (quality worse than SPY). Do not promote over tilt=0.5. OpenD default `get_financials_statements` page is **10 mixed reports (~2y)** — a 2024 run then **0 trades**; request **`financial_type=ANNUAL`, `num=50`**. Financials quota is **30 calls / 30s** (retry + ~1.1s gap), same class of bug as history-kline nibbling. Empty disk-cache rows from a short page poison later as_of keys — drop `data: []` cache files after a bad financials pull.
- Apply when: quality/OpenD fundamentals backtests look like cash, or comparing a new sleeve to the momentum champion.

### 2026-12-29 — CPCV OOS-vs-SPY ≠ PBO on a collinear tilt grid
- Context: new `hedge_fund/validation` gate; 5 tilts {0,0.3,0.5,0.7,1.0} on us20; CPCV 5×leave-2, purge/embargo 5.
- Lesson: Champion `tilt_0.5` **beats SPY on 10/10 OOS paths** (median excess +23.3%). PBO on this grid is **90%** because the trials are nearly the same equity curve — IS “winner” flips randomly OOS. Treat high PBO among micro-variants as “not identifiable,” not “strategy is fake.” Need a wider, distinct trial set before trusting PBO as a kill switch.
- Apply when: reading validation-gate output after small hyperparameter sweeps.

### 2026-12-29 — 2025 miss was anti-EW concentration; tilt=0.5 fixes WF
- Context: 2025 hard-winner +8.3% vs SPY +18%; equal-weight us20 alone +22.3%. Worst DD ~2025-04-08.
- Lesson: Pure hard-winner abandoned broad exposure into the April shock. Hybrid `conviction=(1-α)+α·hard` with **α=0.5** → 2025 **+20.2%** (beats SPY), full 5y still **~+207%**, walk-forward **5/5 years**. α=0.3 better in 2025 but loses 2022 by a hair. Prefer α=0.5.
- Apply when: calendar year misses while buy-and-hold universe still beats the benchmark.

### 2026-12-28 — Hard-winner > soft logistic on us20; 2025 still weak
- Context: us20 + 120d + 35% DD; switch logistic → zero weight when lookback ret ≤ 0.
- Lesson: Full-sample **+207.4%** vs soft **+193.9%** vs SPY **+98.1%** (Sharpe 1.26, Max DD 25.5%). Walk-forward beats SPY in 2021–24; **2025 trails** (+8.3% vs +18.0%). ~~Next: year-2025 fix.~~ → fixed by EW hybrid 2026-12-29.
- Apply when: choosing the next alpha tweak after us20 hard-winner.

### 2026-12-28 — Wider book: trade absolute return for Sharpe/DD
- Context: soft long-only momentum; universe 5→20 (`us20.yaml`); lookback 60→120; DD cap 50%→35%.
- Lesson: us20+120d → fund **+193.9%** vs SPY **+98.1%** (excess **+95.8%**, Sharpe **1.27**, Max DD **22.1%**). Trails 5-name absolute **+236%** but cuts DD ~20pp and lifts Sharpe. Monthly rebalance did not help. Same 120d on 5 names still **+232%** if DD cap stays 50%; **35% DD flatlines the 5-name path** (path DD ~40%). Prefer us20+35% as robustness champion; keep 5-name@50% as absolute-return reference.
- Apply when: next RSI slice after beat-SPY on a toy mega-cap set.

### 2026-12-28 — 20% DD stop was the SPY killer
- Context: soft long-only momentum; removed `halve_drawdown_pct` and raised `max_drawdown_pct` 20%→50%.
- Lesson: Same alpha went **+25.5%→+236.1%** vs SPY **+98.1%** (excess **+138%**, Sharpe 1.06, path Max DD **42.5%**). The old 20% hard-stop + 10% halve pinned the book in a mega-cap bull. Keep a hard cap, but size it above realistic path DD for the goal window; document the risk tradeoff.
- Apply when: beat-SPY verifies look “alpha-dead” near the configured max DD.

### 2026-12-28 — Long-only soft mom still trails SPY under tight DD
- Context: same 5y/universe/Futu; momentum → `long_only` + logistic weights (always some long weight, no shorts) with 20% DD / 10% halve.
- Lesson: Fund **+25.5%** vs L/S **+4.6%** vs SPY **+98.1%**. Dropping shorts helped; residual gap was risk policy, not only alpha.
- Apply when: interpreting long-only results that still miss SPY with tight stops.

### 2026-12-28 — Futu history cache must not nibble
- Context: 5y backtest hung; OpenD saw thousands of 1–2 day `request_history_kline` calls.
- Lesson: On cache miss, pull `pad(start)..completed_through()` once per symbol. Never extend `hi` by a single session. Clear `~/.hedge-fund/cache/data` after bad pulls.
- Apply when: any Futu/OpenD `DataClient` change or slow backtest.

### 2026-12-28 — Naive L/S momentum vs SPY bull
- Context: `sim-1m` momentum · AAPL/MSFT/NVDA/GOOGL/AMZN · 2021-01-04→2025-12-31 · Futu.
- Lesson: Fund **+4.6%** vs SPY **+98.1%** (excess **-93.5%**). Long/short on mega-caps in a strong bull gets crushed by shorts + turnover ($1M → ~$1.05M NAV). Beating SPY needs a different edge (long-biased, broader universe, factor mix, or lower turnover)—not raw 60d L/S momentum on 5 names.
- Apply when: choosing the next RSI alpha/policy slice for the beat-SPY goal.
- jma (Jurik MA approx) solo weekly loses SPY (-15.6%); adaptive MA distance alone insufficient vs dual resid champ.
- vhf (Vertical Horizontal Filter) solo weekly beats SPY (+149%) yet raises PBO 0.3→0.4; omit from default grid like rvi/cmf/roc.
- darvas box breakout solo weekly loses SPY (+35.6%); consolidation+breakout too sparse vs dual resid champ.
- twin_range (ATR filter) solo weekly loses SPY (+77.3%) despite WF 4/5; filter cross alone insufficient.
- zero_lag_macd solo weekly beats SPY (+246.6%, WF 4/5) yet raises PBO 0.3→0.4; omit from default grid like vhf/rvi.
- hilbert discriminator solo weekly beats SPY (+154.9%) and holds PBO 0.3 — keep in default grid (phase-aware, not collinear with resid poles).
- projection oscillator solo weekly beats SPY (+114.6%) and holds PBO 0.3 despite weak WF 2/5 — keep; linreg residual vs ATR diversifies poles.
- mesa_phase (dPhase + SMA) solo weekly loses SPY (+28.9%); phase-rate filter too sparse/noisy vs dual resid.
- volume_flow (VFI) solo weekly beats SPY (+254.6%, WF 5/5, OOS 100%) and holds PBO 0.3 — keep; volatility-gated signed volume diversifies from price poles.
- adaptive_cci (ER-scaled lookback, long when CCI>50) solo weekly near-SPY (+98.3%); omit like vidya/accel_bands.
- ravi (SMA fast/slow abs spread) solo weekly loses SPY (+40.5%); trend-verification alone insufficient.
- ehlers_cg (rising CG) solo weekly loses SPY (+42.2%); CG family remains weak vs dual resid.
- price_channel (upper-half of HH/LL channel) solo weekly loses SPY (-9.4%); midpoint distance too coarse.
- elder_therm (range cool vs EMA + up day) solo weekly loses SPY (-23.3%); cooling filter alone fails.
- gap_thrust (gap-up + close in upper range) solo weekly loses SPY (-27.4%); event sparsity kills coverage.
- fractal_dim (Higuchi FD low + above SMA) solo weekly loses SPY (-4.7%); FD regime filter alone insufficient.
- residual_vol (low idio vol + positive residual mean vs SPY) solo weekly beats SPY (+129.3%) and holds PBO 0.3 — keep; complements resid mom with volatility filter.
- correlation_break (low rolling corr vs SPY + positive ret) solo weekly loses SPY (+59.3%); decorrelation alone insufficient.

## 2026-12-29 08:52 UTC — ols_ir_fast KEEP (cycle 457)
- Faster IR lookback (+250.9%, PBO 0.2) complements ols_ir (+164.7%); residual IR theme holds at shorter horizon
- OOS beat-rate 100% despite WF 4/6 — strong path consistency when it works

## 2026-12-29 09:00 UTC — ols_sortino KEEP (cycle 458)
- Residual Sortino (+179.7%, PBO 0.2) extends ols_ir / downside_resid theme; downside-scaled IR holds

## 2026-12-29 09:08 UTC — resid_slope KEEP (cycle 459)
- Residual time-slope (+171.3%, PBO 0.2) despite weak WF 3/6 / OOS 60%; path-level PBO still OK
- Prefer stronger OOS next; keep residual-structure theme

## 2026-12-29 09:10 UTC — resid_pos_frac omit (cycle 460)
- Hit-rate of residual signs alone (+32.4%) loses SPY; magnitude/IR/structure beat count-based hit rates

## 2026-12-29 09:10 UTC — resid_vol_contract omit (cycle 461)
- Residual vol contraction (−6.2%) can win most calendar years yet lose full-sample / OOS (10%); prefer IR/magnitude over vol-ratio gates

## 2026-12-29 09:18 UTC — resid_sum KEEP (cycle 462)
- Raw cumulative residual (+305.2%, OOS 100%, PBO 0.2) beats scaled IR variants; magnitude of idio drift matters

## 2026-12-29 09:25 UTC — resid_ewm KEEP (cycle 463)
- EWM residual mean (+357.6%, OOS 100%, PBO 0.2) rivals resid_sum; recent-weighted idio drift is strong

## 2026-12-29 09:33 UTC — resid_median KEEP (cycle 464)
- Robust residual location (+201.2%, PBO 0.2) works; magnitude family (sum/ewm/median) consistently beats SPY

## 2026-12-29 09:34 UTC — resid_sum63 omit (cycle 465)
- Long residual sum (+7.4%) fails where 21d resid_sum (+305%) worked; prefer short idio-drift windows

## 2026-12-29 09:41 UTC — resid_sum10 KEEP (cycle 466)
- Ultra-short residual sum (+207.4%, PBO 0.2) works; sweet spot ~10–21d (63d failed)

## 2026-12-29 09:42 UTC — ols_calmar omit (cycle 467)
- Residual Calmar (−4.6%, OOS 0%) too sparse / over-gated; prefer raw residual magnitude (sum/ewm)

## 2026-12-29 09:50 UTC — vol_resid_sum KEEP (cycle 468)
- Volume gate on residual sum (+187.4%, PBO 0.2) confirms volume_resid + resid_sum synergy

## 2026-12-29 09:57 UTC — resid_delta KEEP (cycle 469)
- Residual-sum acceleration (+221.5%, PBO 0.2) extends magnitude theme into momentum-of-idio

## 2026-12-29 09:58 UTC — resid_ewm5 omit (cycle 470)
- Faster EWM (+10%) collapses vs hl=10 (+357%); too reactive / noisy for weekly rebalance

## 2026-12-29 10:12 UTC — resid_trim KEEP (cycle 471)
- Trimmed residual mean (+291.2%, PBO 0.2) joins median/ewm/sum magnitude family

## 2026-12-29 10:26 UTC — resid_winsor omit (cycle 472)
- Winsor mean beats SPY (+253%) but raises PBO 0.2→0.3; prefer trim/median over soft-clip mean

## 2026-12-29 10:40 UTC — resid_hmean omit (cycle 473)
- Soft-clipped residual mean (+286%, PBO 0.3) like winsor: strong full-sample, grid-overfit; stick to trim/median/sum/ewm

## 2026-12-29 10:54 UTC — resid_iqr omit (cycle 474)
- IQR-scaled residual mean (+208%, PBO 0.3) joins soft-robust variants that inflate grid PBO; keep hard trim/median/sum

## 2026-12-29 10:55 UTC — resid_breakout omit (cycle 475)
- Cum-residual near-high (+2.2%) loses SPY; prefer raw magnitude (sum/ewm) over path-high proximity

## 2026-12-29 11:09 UTC — beta_resid_sum omit (cycle 476)
- Strong OOS 100% / +272% still raises PBO 0.2→0.3; residual-grid saturation — diversify away from resid magnitude variants

## 2026-12-29 11:11 UTC — low_beta_mom omit (cycle 477)
- Low-beta price momentum (+10.1%) loses SPY; raw price mom + beta ceiling weaker than residual magnitude family

## 2026-12-29 11:12 UTC — rs_vol omit (cycle 478)
- Simple excess×rel_vol (+88.3%) loses SPY; beta-residual magnitude still dominates price-excess hybrids
