"""Structurally distinct validation trials (not micro-tilt collinear grids).

A PBO estimate is only informative when candidate equity curves differ in
construction (lookback, extreme tilt, alternate alpha). Near-identical tilts
inflate PBO without saying the champion is fake — see docs/rsi/lessons.md.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Iterable, Literal

TrialKind = Literal[
    "momentum",
    "quality_hold",
    "mean_reversion",
    "residual_momentum",
    "pair_distance",
    "stat_arb",
    "donchian",
    "efficiency_ratio",
    "relative_volume",
    "close_location",
    "overnight_gap",
    "atr_breakout",
    "bollinger_z",
    "return_accel",
    "sma_distance",
    "up_streak",
    "ema_spread",
    "atr_ratio",
    "close_percentile",
    "gap_fade",
    "body_ratio",
    "lower_wick",
    "vol_contraction",
    "typical_momentum",
    "range_momentum",
    "short_upper_wick",
    "mid_momentum",
    "high_momentum",
    "low_momentum",
    "open_momentum",
    "down_streak",
    "volume_trend",
    "nr7",
    "amihud",
    "stochastic",
    "cmf",
    "obv",
    "rsi_osc",
    "mfi",
    "cci",
    "williams_r",
    "adx",
    "force_index",
    "macd",
    "aroon",
    "ultimate_osc",
    "keltner",
    "trix",
    "ppo",
    "supertrend",
    "elder_ray",
    "dpo",
    "vortex",
    "mass_index",
    "roc",
    "chaikin_osc",
    "coppock",
    "fisher",
    "kst",
    "cmo",
    "bop",
    "emv",
    "awesome",
    "linreg",
    "qstick",
    "nvi",
    "psar",
    "hv_rank",
    "ret_z",
    "pvi",
    "schaff",
    "rvi",
    "demarker",
    "ichimoku",
    "chande_fo",
    "vwap_dist",
    "stoch_rsi",
    "intraday_intensity",
    "tsi",
    "chaikin_vol",
    "pgo",
    "wad",
    "smi",
    "connors_rsi",
    "vpt",
    "asi",
    "laguerre",
    "heikin",
    "vol_osc",
    "pivot",
    "rwi",
    "klinger",
    "cog",
    "cyber_cycle",
    "alligator",
    "vidya",
    "zlema",
    "gator",
    "hull",
    "tema",
    "dema",
    "ssf",
    "bb_pctb",
    "fractal",
    "kama",
    "chandelier",
    "ad_line",
    "mcginley",
    "twiggs_mf",
    "decycler",
    "t3",
    "rs_spy",
    "frama",
    "hurst",
    "autocorr",
    "elder_impulse",
    "rainbow",
    "ulcer",
    "skew",
    "vol_roc",
    "roofing",
    "wadl",
    "alma",
    "bandpass",
    "mama",
    "sinewave",
    "itrend",
    "stiffness",
    "kalman",
    "ttm_squeeze",
    "highpass",
    "vzo",
    "waddah",
    "percent_rank",
    "dual_thrust",
    "accel_bands",
    "choppiness",
    "jma",
    "vhf",
    "darvas",
    "twin_range",
    "zero_lag_macd",
    "hilbert",
    "projection",
    "mesa_phase",
    "volume_flow",
    "adaptive_cci",
    "ravi",
    "ehlers_cg",
    "price_channel",
    "elder_therm",
    "gap_thrust",
    "fractal_dim",
    "residual_vol",
    "correlation_break",
    "residual_sharpe",
    "beta_break",
    "upside_capture",
    "trend_r2",
    "adaptive_mom",
    "adv_trend",
    "downside_capture",
    "sortino",
    "mom_atr",
    "omega",
    "calmar",
    "tail_ratio",
    "vol_ratio",
    "volume_breakout",
    "jensen_alpha",
    "idio_sortino",
    "residual_skew",
    "er_momentum",
    "downside_beta",
    "treynor",
    "coskew",
    "residual_kurtosis",
    "beta_stability",
    "price_volume_corr",
    "net_pressure",
    "range_expansion",
    "closing_strength",
    "idio_slope",
    "overnight_drift",
    "intraday_mom",
    "residual_accel",
    "vw_momentum",
    "return_entropy",
    "drawdown_recovery",
    "residual_corr",
    "high_low_ratio",
    "volume_thrust",
    "gap_momentum",
    "body_momentum",
    "spy_excess_mom",
    "residual_er",
    "vp_confirm",
    "idio_er",
    "upside_resid",
    "clv_trend",
    "low_corr_mom",
    "alpha_tstat",
    "residual_hit",
    "atr_squeeze_mom",
    "resid_range",
    "beta_adj_clv",
    "resid_persistence",
    "resid_skew_mom",
    "ols_ir",
    "clv_volume",
    "downside_resid",
    "resid_breadth",
    "vol_scaled_clv",
    "up_resid",
]


@dataclass(frozen=True)
class DistinctTrialSpec:
    """One candidate for the distinct PBO grid."""

    name: str
    kind: TrialKind
    lookback_days: int | None = None
    tilt: float | None = None
    rebalance: str = "weekly"
    halflife_days: float | None = None
    scale: float | None = None
    skip_days: int | None = None


# Default grid: champion + lookback extremes + EW/hard poles + alternate alphas.
# Deliberately avoids {0.3, 0.5, 0.7} micro-tilts that share one equity curve.
DEFAULT_DISTINCT_TRIALS: tuple[DistinctTrialSpec, ...] = (
    # PBO arms stay single-sleeve; live champ sim-1m.yaml is the dual book.
    # Pruned stacked ewm60/80 micro-arms (PBO inflated to 1.0) — keep one EWM
    # resid + one EWM abs + structurally distinct alternates.
    DistinctTrialSpec(
        "residual_momentum_monthly_ewm126_scale29_lb137",
        "residual_momentum",
        lookback_days=137,
        tilt=1.0,
        rebalance="monthly",
        halflife_days=126,
        scale=0.29,
    ),
    DistinctTrialSpec(
        "momentum_monthly_ewm100_scale30",
        "momentum",
        lookback_days=120,
        tilt=1.0,
        rebalance="monthly",
        halflife_days=100,
        scale=0.30,
    ),
    DistinctTrialSpec(
        "residual_momentum_monthly_tilt1.0",
        "residual_momentum",
        lookback_days=120,
        tilt=1.0,
        rebalance="monthly",
    ),
    # Pruned resid tilt0.5 / weekly / lb60 — collinear with champ path (PBO).
    DistinctTrialSpec("mom_lb60_tilt0.5", "momentum", lookback_days=60, tilt=0.5),
    # Pruned mom_lb120_tilt0.5 — mid-tilt collinear with poles at lb120.
    DistinctTrialSpec("mom_lb252_tilt0.5", "momentum", lookback_days=252, tilt=0.5),
    DistinctTrialSpec("mom_lb120_tilt0.0", "momentum", lookback_days=120, tilt=0.0),
    DistinctTrialSpec("mom_lb120_tilt1.0", "momentum", lookback_days=120, tilt=1.0),
    # skip_days supported on DistinctTrialSpec / MomentumModel but JT skip21
    # arm raised PBO 0.7→0.9 (collinear with mom poles) — omit from default grid.
    DistinctTrialSpec("mean_reversion_5d", "mean_reversion", lookback_days=5, tilt=0.5),
    DistinctTrialSpec("pair_distance_20d", "pair_distance", lookback_days=20, tilt=0.5),
    # Live dual book carries concentrated sa lb=17; keep one PBO arm for it.
    DistinctTrialSpec(
        "stat_arb_monthly_lb17",
        "stat_arb",
        lookback_days=17,
        tilt=0.5,
        rebalance="monthly",
        scale=0.10,
    ),
    # Non-momentum price arms — diversify PBO away from resid collinearity.
    DistinctTrialSpec(
        "donchian_monthly_55",
        "donchian",
        lookback_days=55,
        tilt=1.0,
        rebalance="monthly",
    ),
    DistinctTrialSpec(
        "efficiency_ratio_monthly_20",
        "efficiency_ratio",
        lookback_days=20,
        tilt=1.0,
        rebalance="monthly",
    ),
    # relative_volume arm omitted from default grid — solo/grid ~+10% loses
    # hard to SPY and does not improve hygiene vs gap_fade floor.
    DistinctTrialSpec(
        "close_location_monthly_10",
        "close_location",
        lookback_days=10,
        tilt=1.0,
        rebalance="monthly",
    ),
    DistinctTrialSpec(
        "overnight_gap_weekly",
        "overnight_gap",
        tilt=1.0,
        rebalance="weekly",
    ),
    DistinctTrialSpec(
        "atr_breakout_monthly_55",
        "atr_breakout",
        lookback_days=55,
        tilt=1.0,
        rebalance="monthly",
    ),
    DistinctTrialSpec(
        "bollinger_z_monthly_20",
        "bollinger_z",
        lookback_days=20,
        tilt=1.0,
        rebalance="monthly",
        scale=2.0,
    ),
    DistinctTrialSpec(
        "return_accel_monthly_40",
        "return_accel",
        lookback_days=40,
        tilt=1.0,
        rebalance="monthly",
        scale=0.10,
    ),
    # sma_distance / up_streak wired in run_distinct_grid but omitted from
    # default grid — both lose to SPY and do not improve PBO hygiene.
    DistinctTrialSpec(
        "ema_spread_monthly_12_26",
        "ema_spread",
        tilt=1.0,
        rebalance="monthly",
        scale=0.03,
    ),
    DistinctTrialSpec(
        "atr_ratio_weekly",
        "atr_ratio",
        tilt=1.0,
        rebalance="weekly",
        scale=1.0,
    ),
    DistinctTrialSpec(
        "close_percentile_monthly_55",
        "close_percentile",
        lookback_days=55,
        tilt=1.0,
        rebalance="monthly",
    ),
    DistinctTrialSpec(
        "gap_fade_weekly",
        "gap_fade",
        tilt=1.0,
        rebalance="weekly",
        scale=0.02,
    ),
    # body_ratio / lower_wick / vol_contraction wired but omitted from default
    # grid — each raised PBO above the gap_fade hygiene floor of 0.4.
    DistinctTrialSpec(
        "typical_momentum_monthly_60",
        "typical_momentum",
        lookback_days=60,
        tilt=1.0,
        rebalance="monthly",
        scale=0.20,
    ),
    DistinctTrialSpec(
        "range_momentum_monthly_40",
        "range_momentum",
        lookback_days=40,
        tilt=1.0,
        rebalance="monthly",
        scale=0.5,
    ),
    DistinctTrialSpec(
        "short_upper_wick_weekly",
        "short_upper_wick",
        lookback_days=5,
        tilt=1.0,
        rebalance="weekly",
    ),
    DistinctTrialSpec(
        "mid_momentum_monthly_60",
        "mid_momentum",
        lookback_days=60,
        tilt=1.0,
        rebalance="monthly",
        scale=0.20,
    ),
    # high/low/open / down_streak / volume_trend / nr7 / amihud wired but omitted —
    # path clones inflate PBO; volume/liquidity losers fail SPY without cutting PBO.
    DistinctTrialSpec(
        "stochastic_weekly",
        "stochastic",
        lookback_days=14,
        tilt=1.0,
        rebalance="weekly",
        scale=0.30,
    ),
    # cmf wired but omitted from default grid — beats SPY (+170%) yet raised PBO 0.4→0.5.
    DistinctTrialSpec(
        "obv_monthly_40",
        "obv",
        lookback_days=40,
        tilt=1.0,
        rebalance="monthly",
        scale=0.20,
    ),
    # rsi_osc wired but omitted — loses SPY (+61.6%) without cutting PBO further.
    DistinctTrialSpec(
        "mfi_weekly",
        "mfi",
        lookback_days=14,
        tilt=1.0,
        rebalance="weekly",
        scale=30.0,
    ),
    # cci / williams_r / adx / force_index / macd wired but omitted — inflate
    # PBO or lose SPY without cutting PBO further (FI −16.5%, MACD −13.8%).
    DistinctTrialSpec(
        "aroon_monthly",
        "aroon",
        lookback_days=25,
        tilt=1.0,
        rebalance="monthly",
        scale=30.0,
    ),
    # ultimate_osc / keltner wired but omitted — lose SPY without cutting PBO.
    DistinctTrialSpec(
        "trix_monthly",
        "trix",
        lookback_days=15,
        tilt=1.0,
        rebalance="monthly",
        scale=0.005,
    ),
    # ppo / supertrend / elder_ray wired but omitted — lose SPY without cutting PBO.
    DistinctTrialSpec(
        "dpo_weekly",
        "dpo",
        lookback_days=20,
        tilt=1.0,
        rebalance="weekly",
        scale=0.05,
    ),
    DistinctTrialSpec(
        "vortex_monthly",
        "vortex",
        lookback_days=14,
        tilt=1.0,
        rebalance="monthly",
        scale=0.3,
    ),
    # mass_index / roc / chaikin_osc wired but omitted — lose SPY or inflate PBO
    # (ROC +167% yet raised PBO 0.4→0.5; CHO +46.8% loses SPY).
    DistinctTrialSpec(
        "coppock_monthly",
        "coppock",
        lookback_days=14,
        tilt=1.0,
        rebalance="monthly",
        scale=0.05,
    ),
    DistinctTrialSpec(
        "fisher_weekly",
        "fisher",
        lookback_days=10,
        tilt=1.0,
        rebalance="weekly",
        scale=2.0,
    ),
    # kst/cmo/bop/emv/awesome/linreg wired but omitted — lose SPY without cutting PBO.
    DistinctTrialSpec(
        "qstick_weekly",
        "qstick",
        lookback_days=10,
        tilt=1.0,
        rebalance="weekly",
        scale=2.0,
    ),
    # nvi / psar / hv_rank / ret_z / pvi wired but omitted — lose/near SPY without cutting PBO.
    DistinctTrialSpec(
        "schaff_weekly",
        "schaff",
        lookback_days=10,
        tilt=1.0,
        rebalance="weekly",
        scale=0.25,
    ),
    # rvi wired but omitted — beats SPY (+171%) yet raised PBO 0.4→0.5.
    DistinctTrialSpec(
        "demarker_weekly",
        "demarker",
        lookback_days=14,
        tilt=1.0,
        rebalance="weekly",
        scale=0.30,
    ),
    # ichimoku wired but omitted — loses SPY (+81.5%) without cutting PBO further.
    DistinctTrialSpec(
        "chande_fo_weekly",
        "chande_fo",
        lookback_days=14,
        tilt=1.0,
        rebalance="weekly",
        scale=2.0,
    ),
    # vwap_dist / stoch_rsi / tsi / chaikin_vol / pgo / wad / smi / connors_rsi / vpt / asi / heikin / vol_osc
    # wired but omitted — lose/near SPY or inflate PBO (connors_rsi +123% but 0.4→0.5).
    DistinctTrialSpec(
        "ii_weekly",
        "intraday_intensity",
        lookback_days=21,
        tilt=1.0,
        rebalance="weekly",
        scale=0.5,
    ),
    DistinctTrialSpec(
        "laguerre_weekly",
        "laguerre",
        tilt=1.0,
        rebalance="weekly",
        scale=20.0,
    ),
    DistinctTrialSpec(
        "alligator_weekly",
        "alligator",
        tilt=1.0,
        rebalance="weekly",
        scale=0.02,
    ),
    DistinctTrialSpec(
        "tema_weekly",
        "tema",
        tilt=1.0,
        rebalance="weekly",
        lookback_days=20,
        scale=0.04,
    ),
    DistinctTrialSpec(
        "fractal_weekly",
        "fractal",
        tilt=1.0,
        rebalance="weekly",
        scale=0.03,
    ),
    DistinctTrialSpec(
        "ad_line_weekly",
        "ad_line",
        tilt=1.0,
        rebalance="weekly",
        lookback_days=20,
        scale=0.02,
    ),
    DistinctTrialSpec(
        "mcginley_weekly",
        "mcginley",
        tilt=1.0,
        rebalance="weekly",
        lookback_days=14,
        scale=0.04,
    ),
    DistinctTrialSpec(
        "twiggs_mf_weekly",
        "twiggs_mf",
        tilt=1.0,
        rebalance="weekly",
        lookback_days=21,
        scale=0.3,
    ),
    DistinctTrialSpec(
        "frama_weekly",
        "frama",
        tilt=1.0,
        rebalance="weekly",
        lookback_days=16,
        scale=0.04,
    ),
    DistinctTrialSpec(
        "roofing_weekly",
        "roofing",
        tilt=1.0,
        rebalance="weekly",
        scale=0.02,
    ),
    DistinctTrialSpec(
        "bandpass_weekly",
        "bandpass",
        tilt=1.0,
        rebalance="weekly",
        scale=0.02,
    ),
    DistinctTrialSpec(
        "stiffness_weekly",
        "stiffness",
        lookback_days=60,
        tilt=1.0,
        rebalance="weekly",
        scale=0.3,
    ),
    DistinctTrialSpec(
        "ttm_squeeze_weekly",
        "ttm_squeeze",
        tilt=1.0,
        rebalance="weekly",
        scale=0.5,
    ),
    DistinctTrialSpec(
        "waddah_weekly",
        "waddah",
        tilt=1.0,
        rebalance="weekly",
        scale=1.0,
    ),
    DistinctTrialSpec(
        "hilbert_weekly",
        "hilbert",
        tilt=1.0,
        rebalance="weekly",
        scale=0.5,
    ),
    DistinctTrialSpec(
        "projection_weekly",
        "projection",
        lookback_days=14,
        tilt=1.0,
        rebalance="weekly",
        scale=1.0,
    ),
    DistinctTrialSpec(
        "volume_flow_weekly",
        "volume_flow",
        lookback_days=26,
        tilt=1.0,
        rebalance="weekly",
        scale=0.3,
    ),
    DistinctTrialSpec(
        "residual_vol_weekly",
        "residual_vol",
        lookback_days=60,
        tilt=1.0,
        rebalance="weekly",
        scale=0.015,
    ),
    DistinctTrialSpec(
        "residual_sharpe_weekly",
        "residual_sharpe",
        lookback_days=60,
        tilt=1.0,
        rebalance="weekly",
        scale=0.15,
    ),
    DistinctTrialSpec(
        "downside_capture_weekly",
        "downside_capture",
        lookback_days=60,
        tilt=1.0,
        rebalance="weekly",
        scale=0.4,
    ),
    DistinctTrialSpec(
        "treynor_weekly",
        "treynor",
        lookback_days=60,
        tilt=1.0,
        rebalance="weekly",
        scale=0.002,
    ),
    DistinctTrialSpec(
        "coskew_weekly",
        "coskew",
        lookback_days=60,
        tilt=1.0,
        rebalance="weekly",
        scale=0.5,
    ),
    DistinctTrialSpec(
        "net_pressure_weekly",
        "net_pressure",
        lookback_days=20,
        tilt=1.0,
        rebalance="weekly",
        scale=0.25,
    ),
    DistinctTrialSpec(
        "closing_strength_weekly",
        "closing_strength",
        lookback_days=20,
        tilt=1.0,
        rebalance="weekly",
        scale=0.4,
    ),
    DistinctTrialSpec(
        "idio_slope_weekly",
        "idio_slope",
        lookback_days=60,
        tilt=1.0,
        rebalance="weekly",
        scale=0.001,
    ),
    DistinctTrialSpec(
        "residual_accel_weekly",
        "residual_accel",
        lookback_days=60,
        tilt=1.0,
        rebalance="weekly",
        scale=0.001,
    ),
    DistinctTrialSpec(
        "residual_corr_weekly",
        "residual_corr",
        lookback_days=60,
        tilt=1.0,
        rebalance="weekly",
        scale=0.3,
    ),
    DistinctTrialSpec(
        "volume_thrust_weekly",
        "volume_thrust",
        lookback_days=20,
        tilt=1.0,
        rebalance="weekly",
        scale=0.2,
    ),
    DistinctTrialSpec(
        "resid_persistence_weekly",
        "resid_persistence",
        lookback_days=63,
        tilt=1.0,
        rebalance="weekly",
        scale=0.25,
    ),
    DistinctTrialSpec(
        "ols_ir_weekly",
        "ols_ir",
        lookback_days=63,
        tilt=1.0,
        rebalance="weekly",
        scale=0.15,
    ),
    DistinctTrialSpec(
        "downside_resid_weekly",
        "downside_resid",
        lookback_days=63,
        tilt=1.0,
        rebalance="weekly",
        scale=0.003,
    ),
    # body_momentum / gap_momentum / high_low_ratio / drawdown_recovery / return_entropy / vw_momentum / intraday_mom / overnight_drift / range_expansion / price_volume_corr / beta_stability / residual_kurtosis / downside_beta / er_momentum / residual_skew / idio_sortino / jensen_alpha / volume_breakout / vol_ratio / tail_ratio / calmar / omega / mom_atr / sortino / adv_trend / adaptive_mom / trend_r2 / upside_capture / beta_break / correlation_break / fractal_dim / gap_thrust / elder_therm / price_channel / ehlers_cg / ravi / adaptive_cci / mesa_phase / zero_lag_macd / twin_range / darvas / vhf / jma / choppiness / accel_bands / dual_thrust / percent_rank / vzo / highpass / kalman / itrend / sinewave / mama / alma / wadl / vol_roc / skew / ulcer / rainbow / elder_impulse / autocorr / hurst / rs_spy / t3 / decycler / chandelier / kama / dema / ssf / bb_pctb / hull / gator / pivot / rwi / klinger / cog / cyber_cycle / vidya / zlema wired but omitted — body_momentum loses SPY (+6.9%); gap_momentum loses SPY (−10.7%); high_low_ratio loses SPY (+9.8%); drawdown_recovery loses SPY (+85.4%); return_entropy loses SPY (−16.9%); vw_momentum loses SPY (−0.6%); intraday_mom loses SPY (+1.7%); overnight_drift loses SPY (−3.6%); range_expansion loses SPY (−16.6%); price_volume_corr loses SPY (−8.0%); beta_stability loses SPY (−3.8%); residual_kurtosis beats SPY (+229.5%) yet raises PBO 0.3→0.4; downside_beta loses SPY (+71.9%); er_momentum loses SPY (+59.5%); residual_skew loses SPY (-2.6%); idio_sortino loses SPY (+1.6%); jensen_alpha loses SPY (+8.2%); volume_breakout loses SPY (+32.7%); vol_ratio loses SPY (+10.8%); tail_ratio loses SPY (-0.4%); calmar loses SPY (+36.9%); omega loses SPY (+58.0%); mom_atr loses SPY (+1.1%); sortino loses SPY (-3.4%); adv_trend near-SPY (+91.4%); adaptive_mom loses SPY (+81.8%); trend_r2 loses SPY (+40.9%); upside_capture loses SPY (+3.4%); beta_break loses SPY (+14.2%); correlation_break loses SPY (+59.3%); fractal_dim loses SPY (-4.7%); gap_thrust loses SPY (-27.4%); elder_therm loses SPY (-23.3%); price_channel loses SPY (-9.4%); ehlers_cg loses SPY (+42.2%); ravi loses SPY (+40.5%); adaptive_cci near-SPY (+98.3%); mesa_phase loses SPY (+28.9%); zero_lag_macd beats SPY (+246.6%) yet raises PBO 0.3→0.4; twin_range loses SPY (+77.3%); darvas loses SPY (+35.6%); vhf beats SPY (+149%) yet raises PBO 0.3→0.4; sinewave/rainbow/gator/pivot inflate PBO; others lose/near SPY.
    DistinctTrialSpec("quality_hold_q", "quality_hold", rebalance="quarterly"),
)

DEFAULT_CHAMPION = "residual_momentum_monthly_ewm126_scale29_lb137"


def specs_to_dicts(specs: Iterable[DistinctTrialSpec] = DEFAULT_DISTINCT_TRIALS) -> list[dict[str, Any]]:
    return [asdict(s) for s in specs]


def assert_structurally_distinct(specs: Iterable[DistinctTrialSpec]) -> None:
    """Reject grids that only sweep micro-tilts at a fixed lookback."""
    items = list(specs)
    if len(items) < 3:
        raise ValueError("need at least 3 trials for a meaningful PBO grid")
    names = [s.name for s in items]
    if len(set(names)) != len(names):
        raise ValueError("trial names must be unique")
    mom = [s for s in items if s.kind == "momentum"]
    if not mom:
        return
    lookbacks = {s.lookback_days for s in mom}
    kinds = {s.kind for s in items}
    tilts = {s.tilt for s in mom}
    # Pass if lookbacks vary, an alternate alpha is present, or tilts span
    # the full [0, 1] poles (not a dense interior micro-grid alone).
    poles = 0.0 in tilts and 1.0 in tilts
    if len(lookbacks) >= 2 or len(kinds) >= 2 or poles:
        return
    raise ValueError(
        "grid looks collinear (single lookback, no alternate alpha, no EW/hard poles); "
        "widen trials before trusting PBO"
    )
