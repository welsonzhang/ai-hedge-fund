"""FundSpec + StrategySpec + Fund tests — YAML loading, validation, staffing."""

from copy import deepcopy
from unittest.mock import Mock

import pytest
import yaml
from pydantic import ValidationError

from hedge_fund.fund import (
    AllocationPolicy,
    custom_strategy,
    discover_funds,
    format_interval,
    Fund,
    FundSpec,
    load_spec,
    load_strategy,
    normalize_universe,
    save_spec,
    StrategySpec,
)
from hedge_fund.signals import ALPHA_MODEL_REGISTRY, get_horizon_days, get_investment_approach

MINIMAL = {
    "schema_version": 2,
    "name": "test-fund",
    "strategies": [{"name": "event", "models": [{"name": "pead"}], "blend": {"mode": "long_short"}}],
    "risk": {"max_position_pct": 0.25, "max_gross_exposure": 1.0},
}


def test_yaml_load_happy_path(tmp_path):
    path = tmp_path / "fund.yaml"
    path.write_text("schema_version: 2\n" "name: yaml-fund\n" "strategies:\n" "  - name: event\n" "    weight: 2.0\n" "    blend: {mode: long_short}\n" "    models:\n" "      - name: pead\n" "        weight: 3.0\n" "risk:\n" "  max_position_pct: 0.2\n" "  max_gross_exposure: 1.5\n" "capital: 50000\n")
    spec = load_spec(path)
    assert spec.name == "yaml-fund"
    assert spec.strategies[0].weight == 2.0
    assert spec.strategies[0].models[0].weight == 3.0
    assert spec.capital == 50000


def test_load_strategy(tmp_path):
    path = tmp_path / "value.yaml"
    path.write_text("name: value\n" "blend: {mode: long_short}\n" "models:\n" "  - name: buffett\n" "  - name: pead\n")
    strategy = load_strategy(path)
    assert strategy.name == "value"
    assert strategy.weight == 1.0  # slices are a fund-assembly concern
    assert strategy.model_weights == {"buffett": 1.0, "pead": 1.0}


def test_defaults_applied():
    spec = FundSpec(**MINIMAL)
    assert spec.strategies[0].blend.method == "conviction_weighted"
    assert spec.strategies[0].blend.gross_target == 1.0
    assert spec.strategies[0].weight == 1.0
    assert spec.capital == 100_000.0
    assert spec.rebalance == "weekly"
    assert spec.benchmark == "SPY"


def test_rebalance_cadence_validated():
    assert FundSpec(**{**MINIMAL, "rebalance": "daily"}).rebalance == "daily"
    with pytest.raises(ValidationError):
        FundSpec(**{**MINIMAL, "rebalance": "hourly"})


def test_minute_fund_has_an_interval_and_a_window():
    spec = FundSpec(**{**MINIMAL, "rebalance": "minute"})
    assert spec.is_intraday and spec.interval == 1.0 and spec.interval_seconds == 60
    assert spec.window.start == "09:30" and spec.window.end == "16:00"
    assert spec.cadence_label == "every 1m" and spec.window.label == "09:30–16:00 ET"
    half = FundSpec(**{**MINIMAL, "rebalance": "minute", "interval": 0.5, "window": {"start": "07:00", "end": "17:30"}})
    assert half.interval_seconds == 30 and half.cadence_label == "every 30s"
    assert half.window.start_seconds == 7 * 3600 and half.window.end_seconds == 17 * 3600 + 30 * 60
    assert FundSpec(**{**MINIMAL, "rebalance": "minute", "interval": 90}).cadence_label == "every 1h30m"
    assert format_interval(150) == "2m30s" and format_interval(3600) == "1h"
    # The round trip keeps both fields; a daily fund never writes them.
    assert FundSpec.model_validate(half.model_dump()) == half
    assert "interval" in half.model_dump_json() and "window" in half.model_dump_json()
    assert "interval" not in FundSpec(**MINIMAL).model_dump_json()
    assert "window" not in FundSpec(**MINIMAL).model_dump()
    assert not FundSpec(**MINIMAL).is_intraday and FundSpec(**MINIMAL).cadence_label == "weekly"


@pytest.mark.parametrize(
    "overrides,message",
    [
        ({"interval": 0.005}, "floor is 1 second"),  # 0.3s rounds to no bar at all
        ({"interval": 0}, "greater than 0"),
        ({"interval": 60 * 7}, "longer than the 09:30–16:00 ET window"),
        ({"window": {"start": "16:00", "end": "09:30"}}, "open before it closes"),
        ({"window": {"start": "03:59"}}, "outside US extended hours"),
        ({"window": {"end": "20:01"}}, "outside US extended hours"),
        ({"window": {"start": "9:30"}}, "not a time of day"),
        ({"window": {"start": "09:30", "lunch": "12:00"}}, "lunch"),
    ],
)
def test_minute_fund_rejects_bad_intervals_and_windows(overrides, message):
    with pytest.raises(ValidationError, match=message):
        FundSpec(**{**MINIMAL, "rebalance": "minute", **overrides})


def test_interval_and_window_are_refused_on_slower_cadences():
    with pytest.raises(ValidationError, match="interval, window: only a minute fund"):
        FundSpec(**{**MINIMAL, "rebalance": "daily", "interval": 5, "window": {"start": "10:00"}})
    with pytest.raises(ValidationError, match="interval: only a minute fund"):
        FundSpec(**{**MINIMAL, "interval": 5})


def test_benchmark_uppercased():
    assert FundSpec(**{**MINIMAL, "benchmark": "qqq"}).benchmark == "QQQ"


def test_costs_default_to_a_real_cost_model_and_serialize_only_when_changed():
    spec = FundSpec(**MINIMAL)
    assert spec.costs.spread_bps == 5.0 and spec.costs.commission_per_share == 0.005
    assert spec.costs.impact_coefficient == 1.0 and spec.costs.min_trade_pct == 0.005
    # A mandate at the default serializes exactly as it did before costs
    # existed, so every recorded hash still verifies.
    assert "costs" not in spec.model_dump()
    explicit = FundSpec(**{**MINIMAL, "costs": {"spread_bps": 5, "commission_per_share": 0.005}})
    assert explicit.model_dump_json() == spec.model_dump_json()
    free = FundSpec(**{**MINIMAL, "costs": {"spread_bps": 0, "commission_per_share": 0}})
    assert free.model_dump()["costs"] == {
        "spread_bps": 0.0, "commission_per_share": 0.0, "impact_coefficient": 1.0, "min_trade_pct": 0.005,
    }
    tuned = FundSpec(**{**MINIMAL, "costs": {"impact_coefficient": 0.5, "min_trade_pct": 0.01}})
    assert tuned.model_dump()["costs"]["impact_coefficient"] == 0.5
    assert FundSpec.model_validate_json(tuned.model_dump_json()) == tuned
    assert FundSpec.model_validate(free.model_dump()) == free
    with pytest.raises(ValidationError):
        FundSpec(**{**MINIMAL, "costs": {"spread_bps": -1}})


def test_optional_risk_limits_serialize_only_when_set():
    spec = FundSpec(**MINIMAL)
    assert spec.risk.max_net_exposure is None and spec.risk.max_drawdown_pct is None and spec.risk.max_adv_pct is None
    assert set(spec.model_dump()["risk"]) == {"max_position_pct", "max_gross_exposure"}
    full = FundSpec(**{**MINIMAL, "risk": {**MINIMAL["risk"], "max_net_exposure": 0.3,
                                            "max_drawdown_pct": 0.2, "max_adv_pct": 0.05}})
    assert full.model_dump()["risk"]["max_drawdown_pct"] == 0.2
    assert FundSpec.model_validate_json(full.model_dump_json()) == full
    for bad in ({"max_drawdown_pct": 1.0}, {"max_adv_pct": 0}, {"max_net_exposure": -0.1}):
        with pytest.raises(ValidationError):
            FundSpec(**{**MINIMAL, "risk": {**MINIMAL["risk"], **bad}})


def test_typo_key_rejected():
    with pytest.raises(ValidationError):
        FundSpec(**{**MINIMAL, "capitol": 1000})


def test_mandate_carries_no_tickers():
    """A fund is the desk, not a watchlist — `universe` is not a spec field."""
    assert not hasattr(FundSpec(**MINIMAL), "universe")
    with pytest.raises(ValidationError):
        FundSpec(**{**MINIMAL, "universe": ["AAPL"]})


def test_unversioned_files_are_rejected_without_changes(tmp_path):
    path = tmp_path / "old.yaml"
    path.write_text("name: old-fund\n" "universe: [AAPL, MSFT]\n" "strategies:\n" "  - name: event\n" "    models:\n" "      - name: pead\n" "risk:\n" "  max_position_pct: 0.25\n" "  max_gross_exposure: 1.0\n")
    original = path.read_bytes()
    with pytest.raises(ValueError, match="older format") as exc:
        load_spec(path)
    assert str(path) in str(exc.value)
    assert path.read_bytes() == original


def test_normalize_universe():
    assert normalize_universe(["aapl", " msft ", "AAPL"]) == ["AAPL", "MSFT"]
    with pytest.raises(ValueError, match="universe is empty"):
        normalize_universe([])
    with pytest.raises(ValueError, match="universe is empty"):
        normalize_universe(["  "])


def test_duplicate_strategy_name_rejected():
    strategies = [
        {"name": "event", "models": [{"name": "pead"}], "blend": {"mode": "long_short"}},
        {"name": "event", "models": [{"name": "buffett"}], "blend": {"mode": "long_only"}},
    ]
    with pytest.raises(ValidationError, match="duplicate strategy"):
        FundSpec(**{**MINIMAL, "strategies": strategies})


def test_strategy_needs_models():
    with pytest.raises(ValidationError, match="models"):
        StrategySpec(name="empty", models=[], blend={"mode": "long_short"})


def test_unknown_analyst_names_valid_keys():
    strategies = [{"name": "s", "models": [{"name": "lynch-typo"}], "blend": {"mode": "long_short"}}]
    with pytest.raises(ValueError, match="pead"):
        FundSpec(**{**MINIMAL, "strategies": strategies})


def test_fund_staffs_each_strategy_once():
    fund = Fund(FundSpec(**MINIMAL))
    strategy, staff = fund.strategies[0]
    assert strategy.name == "event"
    assert len(staff) == 1
    # The same objects persist for the fund's lifetime — caches survive cycles.
    assert fund.strategies[0][1][0] is staff[0]


@pytest.mark.parametrize(
    "names,mode",
    [
        (["buffett"], "long_only"),
        (["buffett", "munger"], "long_only"),
        (["druckenmiller"], "long_short"),
        (["buffett", "druckenmiller"], "long_short"),
    ],
)
def test_custom_rules_derive_without_constructing_analysts(names, mode, monkeypatch, tmp_path):
    for name in names:
        monkeypatch.setattr(ALPHA_MODEL_REGISTRY[name], "__init__", Mock(side_effect=AssertionError("constructed")))
    strategy = custom_strategy(names)
    assert strategy.blend.mode == mode
    spec = FundSpec(**{**MINIMAL, "strategies": [strategy]})
    path = tmp_path / "new.yaml"
    path.write_text(yaml.safe_dump(spec.model_dump()))
    assert load_spec(path) == spec
    assert FundSpec.model_validate_json(spec.model_dump_json()) == spec


@pytest.mark.parametrize("name", sorted(ALPHA_MODEL_REGISTRY))
def test_all_profiles_are_explicit(name):
    assert get_investment_approach(name) in ("long_only", "long_short")


@pytest.mark.parametrize(
    "name,expected",
    [
        ("buffett", "long_only"),
        ("munger", "long_only"),
        ("graham", "long_only"),
        ("lynch", "long_only"),
        ("cathie_wood", "long_only"),
        ("phil_fisher", "long_only"),
        ("mohnish_pabrai", "long_only"),
        ("rakesh_jhunjhunwala", "long_only"),
        ("momentum", "long_only"),
        ("mean_reversion", "long_only"),
        ("quality_hold", "long_only"),
        ("market_regime", "long_only"),
        ("stat_arb", "long_only"),
        ("residual_momentum", "long_only"),
        ("pair_distance", "long_only"),
        ("donchian", "long_only"),
        ("efficiency_ratio", "long_only"),
        ("relative_volume", "long_only"),
        ("close_location", "long_only"),
        ("overnight_gap", "long_only"),
        ("atr_breakout", "long_only"),
        ("bollinger_z", "long_only"),
        ("return_accel", "long_only"),
        ("sma_distance", "long_only"),
        ("up_streak", "long_only"),
        ("ema_spread", "long_only"),
        ("atr_ratio", "long_only"),
        ("close_percentile", "long_only"),
        ("gap_fade", "long_only"),
        ("body_ratio", "long_only"),
        ("lower_wick", "long_only"),
        ("vol_contraction", "long_only"),
        ("typical_momentum", "long_only"),
        ("range_momentum", "long_only"),
        ("short_upper_wick", "long_only"),
        ("mid_momentum", "long_only"),
        ("high_momentum", "long_only"),
        ("low_momentum", "long_only"),
        ("open_momentum", "long_only"),
        ("down_streak", "long_only"),
        ("volume_trend", "long_only"),
        ("nr7", "long_only"),
        ("amihud", "long_only"),
        ("stochastic", "long_only"),
        ("cmf", "long_only"),
        ("obv", "long_only"),
        ("rsi_osc", "long_only"),
        ("mfi", "long_only"),
        ("cci", "long_only"),
        ("williams_r", "long_only"),
        ("adx", "long_only"),
        ("force_index", "long_only"),
        ("macd", "long_only"),
        ("aroon", "long_only"),
        ("ultimate_osc", "long_only"),
        ("keltner", "long_only"),
        ("trix", "long_only"),
        ("ppo", "long_only"),
        ("supertrend", "long_only"),
        ("elder_ray", "long_only"),
        ("dpo", "long_only"),
        ("vortex", "long_only"),
        ("mass_index", "long_only"),
        ("roc", "long_only"),
        ("chaikin_osc", "long_only"),
        ("coppock", "long_only"),
        ("fisher", "long_only"),
        ("kst", "long_only"),
        ("cmo", "long_only"),
        ("bop", "long_only"),
        ("emv", "long_only"),
        ("awesome", "long_only"),
        ("linreg", "long_only"),
        ("qstick", "long_only"),
        ("nvi", "long_only"),
        ("psar", "long_only"),
        ("hv_rank", "long_only"),
        ("ret_z", "long_only"),
        ("pvi", "long_only"),
        ("schaff", "long_only"),
        ("rvi", "long_only"),
        ("demarker", "long_only"),
        ("ichimoku", "long_only"),
        ("chande_fo", "long_only"),
        ("vwap_dist", "long_only"),
        ("stoch_rsi", "long_only"),
        ("intraday_intensity", "long_only"),
        ("tsi", "long_only"),
        ("chaikin_vol", "long_only"),
        ("pgo", "long_only"),
        ("wad", "long_only"),
        ("smi", "long_only"),
        ("connors_rsi", "long_only"),
        ("vpt", "long_only"),
        ("asi", "long_only"),
        ("laguerre", "long_only"),
        ("heikin", "long_only"),
        ("vol_osc", "long_only"),
        ("pivot", "long_only"),
        ("rwi", "long_only"),
        ("klinger", "long_only"),
        ("cog", "long_only"),
        ("cyber_cycle", "long_only"),
        ("alligator", "long_only"),
        ("vidya", "long_only"),
        ("zlema", "long_only"),
        ("gator", "long_only"),
        ("hull", "long_only"),
        ("tema", "long_only"),
        ("dema", "long_only"),
        ("ssf", "long_only"),
        ("bb_pctb", "long_only"),
        ("fractal", "long_only"),
        ("kama", "long_only"),
        ("chandelier", "long_only"),
        ("ad_line", "long_only"),
        ("mcginley", "long_only"),
        ("twiggs_mf", "long_only"),
        ("decycler", "long_only"),
        ("t3", "long_only"),
        ("rs_spy", "long_only"),
        ("frama", "long_only"),
        ("hurst", "long_only"),
        ("autocorr", "long_only"),
        ("elder_impulse", "long_only"),
        ("rainbow", "long_only"),
        ("ulcer", "long_only"),
        ("skew", "long_only"),
        ("vol_roc", "long_only"),
        ("roofing", "long_only"),
        ("wadl", "long_only"),
        ("alma", "long_only"),
        ("bandpass", "long_only"),
        ("mama", "long_only"),
        ("sinewave", "long_only"),
        ("itrend", "long_only"),
        ("stiffness", "long_only"),
        ("kalman", "long_only"),
        ("ttm_squeeze", "long_only"),
        ("highpass", "long_only"),
        ("vzo", "long_only"),
        ("waddah", "long_only"),
        ("percent_rank", "long_only"),
        ("dual_thrust", "long_only"),
        ("accel_bands", "long_only"),
        ("choppiness", "long_only"),
        ("jma", "long_only"),
        ("vhf", "long_only"),
        ("darvas", "long_only"),
        ("twin_range", "long_only"),
        ("zero_lag_macd", "long_only"),
        ("hilbert", "long_only"),
        ("projection", "long_only"),
        ("mesa_phase", "long_only"),
        ("volume_flow", "long_only"),
        ("adaptive_cci", "long_only"),
        ("ravi", "long_only"),
        ("ehlers_cg", "long_only"),
        ("price_channel", "long_only"),
        ("elder_therm", "long_only"),
        ("gap_thrust", "long_only"),
        ("fractal_dim", "long_only"),
        ("residual_vol", "long_only"),
        ("correlation_break", "long_only"),
        ("residual_sharpe", "long_only"),
        ("beta_break", "long_only"),
        ("upside_capture", "long_only"),
        ("trend_r2", "long_only"),
        ("adaptive_mom", "long_only"),
        ("adv_trend", "long_only"),
        ("downside_capture", "long_only"),
        ("sortino", "long_only"),
        ("mom_atr", "long_only"),
        ("omega", "long_only"),
        ("calmar", "long_only"),
        ("tail_ratio", "long_only"),
        ("vol_ratio", "long_only"),
        ("volume_breakout", "long_only"),
        ("jensen_alpha", "long_only"),
        ("idio_sortino", "long_only"),
        ("residual_skew", "long_only"),
        ("er_momentum", "long_only"),
        ("downside_beta", "long_only"),
        ("treynor", "long_only"),
        ("coskew", "long_only"),
        ("residual_kurtosis", "long_only"),
        ("beta_stability", "long_only"),
        ("price_volume_corr", "long_only"),
        ("net_pressure", "long_only"),
        ("range_expansion", "long_only"),
        ("closing_strength", "long_only"),
        ("idio_slope", "long_only"),
        ("overnight_drift", "long_only"),
        ("intraday_mom", "long_only"),
        ("residual_accel", "long_only"),
        ("vw_momentum", "long_only"),
        ("return_entropy", "long_only"),
        ("drawdown_recovery", "long_only"),
        ("residual_corr", "long_only"),
        ("high_low_ratio", "long_only"),
        ("volume_thrust", "long_only"),
        ("gap_momentum", "long_only"),
        ("body_momentum", "long_only"),
        ("spy_excess_mom", "long_only"),
        ("residual_er", "long_only"),
        ("vp_confirm", "long_only"),
        ("idio_er", "long_only"),
        ("upside_resid", "long_only"),
        ("clv_trend", "long_only"),
        ("low_corr_mom", "long_only"),
        ("alpha_tstat", "long_only"),
        ("residual_hit", "long_only"),
        ("atr_squeeze_mom", "long_only"),
        ("resid_range", "long_only"),
        ("beta_adj_clv", "long_only"),
        ("resid_persistence", "long_only"),
        ("resid_skew_mom", "long_only"),
        ("ols_ir", "long_only"),
        ("clv_volume", "long_only"),
        ("downside_resid", "long_only"),
        ("resid_breadth", "long_only"),
        ("vol_scaled_clv", "long_only"),
        ("up_resid", "long_only"),
        ("volume_resid", "long_only"),
        ("clv_resid", "long_only"),
        ("ols_ir_fast", "long_only"),
        ("ols_sortino", "long_only"),
        ("resid_slope", "long_only"),
        ("resid_pos_frac", "long_only"),
        ("resid_vol_contract", "long_only"),
        ("resid_sum", "long_only"),
        ("resid_ewm", "long_only"),
        ("resid_median", "long_only"),
        ("resid_sum63", "long_only"),
        ("resid_sum10", "long_only"),
        ("ols_calmar", "long_only"),
        ("vol_resid_sum", "long_only"),
        ("resid_delta", "long_only"),
        ("resid_ewm5", "long_only"),
        ("resid_trim", "long_only"),
        ("resid_winsor", "long_only"),
        ("resid_hmean", "long_only"),
        ("resid_iqr", "long_only"),
        ("resid_breakout", "long_only"),
        ("beta_resid_sum", "long_only"),
        ("low_beta_mom", "long_only"),
        ("rs_vol", "long_only"),
        ("dollar_thrust", "long_only"),
        ("turnover_mom", "long_only"),
        ("up_gap_hold", "long_only"),
        ("vol_scaled_mom", "long_only"),
        ("resid_pos_sum", "long_only"),
        ("resid_l1", "long_only"),
        ("resid_ewm21", "long_only"),
        ("ols_ir_mid", "long_only"),
        ("resid_sum30", "long_only"),
        ("resid_sum15", "long_only"),
        ("ols_sortino_fast", "long_only"),
        ("ols_sortino_mid", "long_only"),
        ("resid_median_fast", "long_only"),
        ("resid_slope_fast", "long_only"),
        ("resid_trim_fast", "long_only"),
        ("resid_trim_mid", "long_only"),
        ("resid_delta_fast", "long_only"),
        ("resid_median_mid", "long_only"),
        ("druckenmiller", "long_short"),
        ("michael_burry", "long_short"),
        ("bill_ackman", "long_short"),
        ("aswath_damodaran", "long_short"),
        ("nassim_taleb", "long_short"),
        ("pead", "long_short"),
    ],
)
def test_initial_analyst_approaches(name, expected):
    assert get_investment_approach(name) == expected


@pytest.mark.parametrize("name", sorted(ALPHA_MODEL_REGISTRY))
def test_all_horizons_are_explicit(name):
    assert get_horizon_days(name) > 0


def test_initial_analyst_horizons():
    assert {name: get_horizon_days(name) for name in ALPHA_MODEL_REGISTRY} == {
        "buffett": 252, "munger": 252, "graham": 252, "lynch": 252,
        "cathie_wood": 252, "michael_burry": 252,
        "bill_ackman": 252, "aswath_damodaran": 252,
        "phil_fisher": 252, "mohnish_pabrai": 252, "rakesh_jhunjhunwala": 252,
        "druckenmiller": 126, "nassim_taleb": 126,
        "pead": 60, "momentum": 20, "mean_reversion": 5, "quality_hold": 63,
        "market_regime": 20, "stat_arb": 5, "residual_momentum": 20, "pair_distance": 20,
        "donchian": 20,
        "efficiency_ratio": 20,
        "relative_volume": 5,
        "close_location": 10,
        "overnight_gap": 5,
        "atr_breakout": 20,
        "bollinger_z": 20,
        "return_accel": 20,
        "sma_distance": 20,
        "up_streak": 5,
        "ema_spread": 20,
        "atr_ratio": 10,
        "close_percentile": 20,
        "gap_fade": 5,
        "body_ratio": 5,
        "lower_wick": 5,
        "vol_contraction": 10,
        "typical_momentum": 20,
        "range_momentum": 10,
        "short_upper_wick": 5,
        "mid_momentum": 20,
        "high_momentum": 20,
        "low_momentum": 20,
        "open_momentum": 20,
        "down_streak": 5,
        "volume_trend": 10,
        "nr7": 5,
        "amihud": 10,
        "stochastic": 10,
        "cmf": 10,
        "obv": 20,
        "rsi_osc": 10,
        "mfi": 10,
        "cci": 10,
        "williams_r": 10,
        "adx": 20,
        "force_index": 10,
        "macd": 20,
        "aroon": 20,
        "ultimate_osc": 10,
        "keltner": 20,
        "trix": 20,
        "ppo": 20,
        "supertrend": 20,
        "elder_ray": 20,
        "dpo": 20,
        "vortex": 20,
        "mass_index": 20,
        "roc": 20,
        "chaikin_osc": 10,
        "coppock": 63,
        "fisher": 10,
        "kst": 40,
        "cmo": 14,
        "bop": 14,
        "emv": 14,
        "awesome": 34,
        "linreg": 20,
        "qstick": 10,
        "nvi": 20,
        "psar": 20,
        "hv_rank": 20,
        "ret_z": 20,
        "pvi": 20,
        "schaff": 20,
        "rvi": 10,
        "demarker": 14,
        "ichimoku": 26,
        "chande_fo": 14,
        "vwap_dist": 20,
        "stoch_rsi": 14,
        "intraday_intensity": 21,
        "tsi": 25,
        "chaikin_vol": 10,
        "pgo": 14,
        "wad": 20,
        "smi": 20,
        "connors_rsi": 5,
        "vpt": 20,
        "asi": 20,
        "laguerre": 14,
        "heikin": 20,
        "vol_osc": 14,
        "pivot": 5,
        "rwi": 14,
        "klinger": 34,
        "cog": 10,
        "cyber_cycle": 14,
        "alligator": 13,
        "vidya": 20,
        "zlema": 20,
        "gator": 13,
        "hull": 16,
        "tema": 20,
        "dema": 20,
        "ssf": 10,
        "bb_pctb": 20,
        "fractal": 5,
        "kama": 10,
        "chandelier": 22,
        "ad_line": 20,
        "mcginley": 14,
        "twiggs_mf": 21,
        "decycler": 40,
        "t3": 5,
        "rs_spy": 63,
        "frama": 16,
        "hurst": 64,
        "autocorr": 20,
        "elder_impulse": 13,
        "rainbow": 34,
        "ulcer": 14,
        "skew": 20,
        "vol_roc": 10,
        "roofing": 48,
        "wadl": 20,
        "alma": 9,
        "bandpass": 20,
        "mama": 20,
        "sinewave": 20,
        "itrend": 20,
        "stiffness": 60,
        "kalman": 20,
        "ttm_squeeze": 20,
        "highpass": 48,
        "vzo": 14,
        "waddah": 26,
        "percent_rank": 20,
        "dual_thrust": 4,
        "accel_bands": 20,
        "choppiness": 14,
        "jma": 14,
        "vhf": 28,
        "darvas": 20,
        "twin_range": 27,
        "zero_lag_macd": 26,
        "hilbert": 20,
        "projection": 14,
        "mesa_phase": 20,
        "volume_flow": 26,
        "adaptive_cci": 20,
        "ravi": 65,
        "ehlers_cg": 10,
        "price_channel": 20,
        "elder_therm": 22,
        "gap_thrust": 5,
        "fractal_dim": 50,
        "residual_vol": 60,
        "correlation_break": 40,
        "residual_sharpe": 60,
        "beta_break": 40,
        "upside_capture": 60,
        "trend_r2": 40,
        "adaptive_mom": 40,
        "adv_trend": 40,
        "downside_capture": 60,
        "sortino": 60,
        "mom_atr": 20,
        "omega": 40,
        "calmar": 60,
        "tail_ratio": 60,
        "vol_ratio": 40,
        "volume_breakout": 20,
        "jensen_alpha": 60,
        "idio_sortino": 60,
        "residual_skew": 60,
        "er_momentum": 40,
        "downside_beta": 60,
        "treynor": 60,
        "coskew": 60,
        "residual_kurtosis": 60,
        "beta_stability": 60,
        "price_volume_corr": 40,
        "net_pressure": 20,
        "range_expansion": 20,
        "closing_strength": 20,
        "idio_slope": 60,
        "overnight_drift": 20,
        "intraday_mom": 20,
        "residual_accel": 60,
        "vw_momentum": 40,
        "return_entropy": 40,
        "drawdown_recovery": 60,
        "residual_corr": 60,
        "high_low_ratio": 40,
        "volume_thrust": 20,
        "gap_momentum": 20,
        "body_momentum": 20,
        "spy_excess_mom": 60,
        "residual_er": 63,
        "vp_confirm": 20,
        "idio_er": 42,
        "upside_resid": 63,
        "clv_trend": 20,
        "low_corr_mom": 60,
        "alpha_tstat": 63,
        "residual_hit": 63,
        "atr_squeeze_mom": 40,
        "resid_range": 63,
        "beta_adj_clv": 42,
        "resid_persistence": 63,
        "resid_skew_mom": 63,
        "ols_ir": 63,
        "clv_volume": 20,
        "downside_resid": 63,
        "resid_breadth": 42,
        "vol_scaled_clv": 14,
        "up_resid": 63,
        "volume_resid": 20,
        "clv_resid": 20,
        "ols_ir_fast": 21,
        "ols_sortino": 63,
        "resid_slope": 42,
        "resid_pos_frac": 42,
        "resid_vol_contract": 63,
        "resid_sum": 21,
        "resid_ewm": 42,
        "resid_median": 42,
        "resid_sum63": 63,
        "resid_sum10": 10,
        "ols_calmar": 63,
        "vol_resid_sum": 21,
        "resid_delta": 21,
        "resid_ewm5": 21,
        "resid_trim": 42,
        "resid_winsor": 42,
        "resid_hmean": 42,
        "resid_iqr": 42,
        "resid_breakout": 42,
        "beta_resid_sum": 63,
        "low_beta_mom": 63,
        "rs_vol": 21,
        "dollar_thrust": 20,
        "turnover_mom": 21,
        "up_gap_hold": 20,
        "vol_scaled_mom": 42,
        "resid_pos_sum": 21,
        "resid_l1": 21,
        "resid_ewm21": 63,
        "ols_ir_mid": 42,
        "resid_sum30": 30,
        "resid_sum15": 15,
        "ols_sortino_fast": 21,
        "ols_sortino_mid": 42,
        "resid_median_fast": 21,
        "resid_slope_fast": 21,
        "resid_trim_fast": 21,
        "resid_trim_mid": 30,
        "resid_delta_fast": 10,
        "resid_median_mid": 30,
    }


@pytest.mark.parametrize("horizon", [None, 0, 1.5, "1y"])
def test_missing_or_invalid_horizon_is_configuration_error(monkeypatch, horizon):
    class NoHorizon:
        investment_approach = "long_only"

        def __init__(self):
            raise AssertionError("must not instantiate")

    if horizon is not None:
        NoHorizon.horizon_days = horizon
    monkeypatch.setitem(ALPHA_MODEL_REGISTRY, "nohorizon", NoHorizon)
    with pytest.raises(ValueError, match="horizon_days"):
        get_horizon_days("nohorizon")
    with pytest.raises(ValueError, match="horizon_days"):
        custom_strategy(["nohorizon"])


@pytest.mark.parametrize("profile", [None, "dollar_neutral"])
def test_missing_or_invalid_profile_is_configuration_error(monkeypatch, profile):
    class InvalidAnalyst:
        def __init__(self):
            raise AssertionError("must not instantiate")

    if profile is not None:
        InvalidAnalyst.investment_approach = profile
    monkeypatch.setitem(ALPHA_MODEL_REGISTRY, "invalid", InvalidAnalyst)
    with pytest.raises(ValueError, match="investment_approach"):
        custom_strategy(["invalid"])


@pytest.mark.parametrize(
    "mutation,field",
    [
        (lambda d: d.pop("schema_version"), "schema_version"),
        (lambda d: d.update(schema_version=3), "schema_version"),
        (lambda d: d.update(universe=["AAPL"]), "universe"),
        (lambda d: d["strategies"][0]["blend"].pop("mode"), "mode"),
        (lambda d: d["strategies"][0]["blend"].update(mode="magic"), "mode"),
        (lambda d: d["strategies"][0]["blend"].update(market_neutral=True), "market_neutral"),
    ],
)
def test_bad_configuration_names_file_and_field(tmp_path, mutation, field):
    data = deepcopy(MINIMAL)
    mutation(data)
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.safe_dump(data))
    with pytest.raises(ValueError) as exc:
        load_spec(path)
    assert str(path) in str(exc.value)
    assert field in str(exc.value)


def test_discovery_is_read_only_and_isolates_invalid_files(tmp_path):
    contents = {
        "valid.yaml": yaml.safe_dump(MINIMAL),
        "old.yaml": "name: old\n",
        "broken.yaml": "[not: valid",
        "empty.yaml": "",
    }
    for name, content in contents.items():
        (tmp_path / name).write_text(content)
    entries = {e.path.name: e for e in discover_funds(tmp_path)}
    assert entries["valid.yaml"].spec.name == "test-fund"
    assert all(entries[name].error for name in contents if name != "valid.yaml")
    assert {p.name: p.read_text() for p in tmp_path.iterdir()} == contents


@pytest.mark.parametrize(
    "names,mode",
    [
        (["buffett"], "long_only"),
        (["buffett", "druckenmiller"], "long_short"),
        (["druckenmiller"], "dollar_neutral"),
        (["druckenmiller"], "long_only"),
        (["buffett"], "long_short"),
    ],
)
def test_all_modes_construct_without_execution_gates(monkeypatch, names, mode):
    strategy = custom_strategy(names)
    strategy.blend.mode = mode
    spec = FundSpec(**{**MINIMAL, "strategies": [MINIMAL["strategies"][0], strategy]})
    for cls in ALPHA_MODEL_REGISTRY.values():
        monkeypatch.setattr(cls, "__init__", lambda self, **kwargs: None)
    fund = Fund(spec)
    assert [s.name for s, _ in fund.strategies] == ["event", "custom"]
    assert len(fund.strategies[1][1]) == len(names)


@pytest.mark.parametrize("blind", [False, True])
def test_blind_reaches_llm_agents_only(monkeypatch, blind):
    """Fund(blind=True) is the backtest's seam: every LLM persona renders
    blind prompts, quant models are constructed exactly as before."""
    seen = {}
    for name, cls in ALPHA_MODEL_REGISTRY.items():
        monkeypatch.setattr(cls, "__init__", lambda self, _name=name, **kwargs: seen.__setitem__(_name, kwargs))
    strategy = custom_strategy(["buffett", "druckenmiller"])
    spec = FundSpec(**{**MINIMAL, "strategies": [MINIMAL["strategies"][0], strategy]})

    Fund(spec, blind=blind)

    assert seen["pead"] == {}
    expected = {"blind": True} if blind else {}
    assert seen["buffett"] == expected
    assert seen["druckenmiller"] == expected


def test_save_spec_round_trips_and_never_overwrites(tmp_path):
    spec = FundSpec(**MINIMAL)
    path = save_spec(spec, tmp_path / "mandates")
    assert path == tmp_path / "mandates" / "test-fund.yaml"
    assert load_spec(path) == spec
    with pytest.raises(FileExistsError):
        save_spec(spec, tmp_path / "mandates")
    assert load_spec(path) == spec


def test_allocation_policy_multiplier_by_hand():
    policy = AllocationPolicy()
    assert (policy.min_evidence, policy.slope, policy.floor, policy.cap) == (20, 0.25, 0.25, 2.0)
    assert policy.multiplier(2.0, 20) == pytest.approx(1.5)
    assert policy.multiplier(-2.0, 20) == pytest.approx(0.5)
    assert policy.multiplier(-4.0, 20) == 0.25      # the floor
    assert policy.multiplier(8.0, 20) == 2.0        # the cap
    assert policy.multiplier(2.0, 19) == 1.0        # not enough evidence
    assert policy.multiplier(None, 50) == 1.0       # nothing graded
    for bad in ({"min_evidence": 1}, {"slope": -0.1}, {"floor": 0}, {"floor": 1.5}, {"cap": 0.9}, {"tilt": 1}):
        with pytest.raises(ValidationError):
            AllocationPolicy(**bad)


def test_allocation_is_absent_unless_the_mandate_names_it():
    # A mandate without the allocator serializes exactly as it did before one existed.
    assert "allocation" not in FundSpec(**MINIMAL).model_dump()
    on = FundSpec(**{**MINIMAL, "allocation": {}})
    assert on.allocation == AllocationPolicy()
    assert on.model_dump()["allocation"] == {
        "mode": "scorecard", "min_evidence": 20, "slope": 0.25, "floor": 0.25, "cap": 2.0,
        "cut_drawdown_pct": None,
    }
    assert FundSpec.model_validate_json(on.model_dump_json()) == on


def test_the_halving_tier_and_factor_caps_serialize_only_when_set():
    spec = FundSpec(**MINIMAL)
    assert not spec.risk.has_factor_limits
    assert set(spec.model_dump()["risk"]) == {"max_position_pct", "max_gross_exposure"}
    full = FundSpec(**{**MINIMAL, "risk": {**MINIMAL["risk"], "halve_drawdown_pct": 0.1, "max_drawdown_pct": 0.2,
                                            "max_beta": 0.5, "max_sector_pct": 0.3, "max_volatility": 0.15}})
    assert full.risk.has_factor_limits
    assert FundSpec.model_validate_json(full.model_dump_json()) == full
    with pytest.raises(ValidationError, match="halve_drawdown_pct must be below max_drawdown_pct"):
        FundSpec(**{**MINIMAL, "risk": {**MINIMAL["risk"], "halve_drawdown_pct": 0.2, "max_drawdown_pct": 0.2}})
    for bad in ({"max_beta": 0}, {"max_sector_pct": 1.5}, {"max_volatility": -0.1}, {"halve_drawdown_pct": 1.0}):
        with pytest.raises(ValidationError):
            FundSpec(**{**MINIMAL, "risk": {**MINIMAL["risk"], **bad}})
