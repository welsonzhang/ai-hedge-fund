"""Distinct-trial grid guards against collinear PBO inflation."""

import pytest

from hedge_fund.validation.distinct_trials import (
    DEFAULT_CHAMPION,
    DEFAULT_DISTINCT_TRIALS,
    DistinctTrialSpec,
    assert_structurally_distinct,
    specs_to_dicts,
)
from hedge_fund.validation.gate import TrialCurve, run_validation_gate


def test_default_grid_is_structurally_distinct():
    assert_structurally_distinct(DEFAULT_DISTINCT_TRIALS)
    assert DEFAULT_CHAMPION in {s.name for s in DEFAULT_DISTINCT_TRIALS}
    assert len(DEFAULT_DISTINCT_TRIALS) >= 5


def test_reject_micro_tilt_only_grid():
    micro = [
        DistinctTrialSpec(f"tilt_{t}", "momentum", lookback_days=120, tilt=t)
        for t in (0.3, 0.5, 0.7)
    ]
    with pytest.raises(ValueError, match="collinear"):
        assert_structurally_distinct(micro)


def test_poles_alone_pass_distinctness():
    poles = [
        DistinctTrialSpec("ew", "momentum", lookback_days=120, tilt=0.0),
        DistinctTrialSpec("mid", "momentum", lookback_days=120, tilt=0.5),
        DistinctTrialSpec("hard", "momentum", lookback_days=120, tilt=1.0),
    ]
    assert_structurally_distinct(poles)


def test_specs_to_dicts_roundtrip_keys():
    rows = specs_to_dicts(DEFAULT_DISTINCT_TRIALS[:2])
    assert rows[0]["name"] == "residual_momentum_monthly_ewm126_scale30_lb137"
    assert rows[0]["rebalance"] == "monthly"
    assert rows[0]["tilt"] == 1.0
    assert rows[0]["halflife_days"] == 126
    assert rows[0]["scale"] == 0.30
    assert rows[0]["lookback_days"] == 137
    assert DEFAULT_CHAMPION == "residual_momentum_monthly_ewm126_scale30_lb137"


def test_fund_for_preserves_zero_tilt():
    """Regression: ``tilt or 0.5`` must not coerce EW (tilt=0) to the hybrid."""
    from pathlib import Path

    from hedge_fund.validation.run_distinct_grid import _fund_for

    fund = _fund_for(
        Path("docs/rsi/mandates/sim-1m-abs-mom.yaml"),
        DistinctTrialSpec("ew", "momentum", lookback_days=120, tilt=0.0),
    )
    assert fund.strategies[0][1][0]._tilt == 0.0


def test_fund_for_residual_momentum():
    from pathlib import Path

    from hedge_fund.signals.residual_momentum import ResidualMomentumModel
    from hedge_fund.validation.run_distinct_grid import _fund_for

    fund = _fund_for(
        Path("docs/rsi/mandates/sim-1m-residmom.yaml"),
        DistinctTrialSpec("rm", "residual_momentum", lookback_days=120, tilt=0.5),
    )
    model = fund.strategies[0][1][0]
    assert isinstance(model, ResidualMomentumModel)
    assert model._tilt == 0.5


def _nav(start: float, daily: float, n: int) -> list[float]:
    out = [start]
    for _ in range(n - 1):
        out.append(out[-1] * (1.0 + daily))
    return out


def _nav_piecewise(segments: list[tuple[float, int]]) -> list[float]:
    """Build NAV from (daily_return, n_days) segments so paths can anti-correlate."""
    out = [100.0]
    for daily, n in segments:
        for _ in range(n):
            out.append(out[-1] * (1.0 + daily))
    return out


def test_distinct_curves_gate_identifies_stable_champion():
    """Structurally different paths: champion beats bench OOS; PBO not forced high."""
    # 5 CPCV groups over ~250 returns → use 260 NAV points.
    n_per = 52
    bench = _nav(100.0, 0.0004, n_per * 5 + 1)
    # Strong: steadily ahead of bench. Crash: loses early, recovers late (rank flips).
    strong = _nav(100.0, 0.0010, n_per * 5 + 1)
    crash = _nav_piecewise([(0.002, n_per), (-0.003, n_per), (0.001, n_per), (-0.001, n_per), (0.0005, n_per)])
    flat = _nav(100.0, 0.00005, n_per * 5 + 1)
    mid = _nav(100.0, 0.0006, n_per * 5 + 1)
    report = run_validation_gate(
        [
            TrialCurve("strong", strong, bench),
            TrialCurve("crash", crash, bench),
            TrialCurve("flat", flat, bench),
            TrialCurve("mid", mid, bench),
        ],
        champion="strong",
        n_groups=5,
        n_test_groups=2,
    )
    assert report.champion_oos_beat_rate >= 0.7
    assert 0.0 <= report.pbo <= 1.0
    # Distinct anti-correlated crash path should not force near-certain overfitting.
    assert report.pbo < 0.9
