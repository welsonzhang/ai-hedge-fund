"""Strategy generator composes registry analysts into candidate specs."""

import pytest

from hedge_fund.research.generator import generate_fund_specs, generate_strategies


def test_generate_strategies_default_mode_from_approach():
    specs = generate_strategies(["momentum", "pead"])
    assert [s.name for s in specs] == ["momentum", "pead"]
    assert specs[0].blend.mode == "long_only"
    assert specs[1].blend.mode == "long_short"
    assert specs[0].models[0].params == {}


def test_generate_strategies_param_grid_expands():
    grid = {
        "momentum": [
            {"lookback_days": 60, "tilt": 0.5},
            {"lookback_days": 120, "tilt": 0.5},
        ]
    }
    specs = generate_strategies(["momentum"], param_grid=grid)
    assert len(specs) == 2
    assert specs[0].models[0].params["lookback_days"] == 60
    assert "lookback_days60" in specs[0].name


def test_generate_fund_specs_wraps_one_sleeve():
    funds = generate_fund_specs(["mean_reversion"])
    assert len(funds) == 1
    assert funds[0].name.startswith("gen-")
    assert funds[0].strategies[0].models[0].name == "mean_reversion"
    assert funds[0].capital == 1_000_000.0


def test_unknown_analyst_raises():
    with pytest.raises(ValueError, match="unknown analyst"):
        generate_strategies(["not_a_real_model"])


def test_multi_pod_packs_all_sleeves_in_one_fund():
    funds = generate_fund_specs(["momentum", "mean_reversion"], multi_pod=True)
    assert len(funds) == 1
    assert len(funds[0].strategies) == 2
    assert funds[0].name.startswith("gen-multi-")
    assert {s.models[0].name for s in funds[0].strategies} == {"momentum", "mean_reversion"}


def test_multi_pod_requires_two_strategies():
    with pytest.raises(ValueError, match="multi_pod"):
        generate_fund_specs(["momentum"], multi_pod=True)
