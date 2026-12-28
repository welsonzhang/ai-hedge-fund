"""Validation gate: Combinatorial Purged CV (CPCV) and Probability of Backtest Overfitting (PBO)."""

from hedge_fund.validation.distinct_trials import (
    DEFAULT_CHAMPION,
    DEFAULT_DISTINCT_TRIALS,
    DistinctTrialSpec,
    assert_structurally_distinct,
)
from hedge_fund.validation.gate import GateReport, TrialCurve, run_validation_gate
from hedge_fund.validation.pbo import probability_of_backtest_overfitting
from hedge_fund.validation.cpcv import iter_cpcv_paths
from hedge_fund.validation.walk_forward import (
    WalkForwardReport,
    YearResult,
    should_flip_champion,
    walk_forward_calendar,
)

__all__ = [
    "DEFAULT_CHAMPION",
    "DEFAULT_DISTINCT_TRIALS",
    "DistinctTrialSpec",
    "GateReport",
    "TrialCurve",
    "WalkForwardReport",
    "YearResult",
    "assert_structurally_distinct",
    "run_validation_gate",
    "probability_of_backtest_overfitting",
    "iter_cpcv_paths",
    "should_flip_champion",
    "walk_forward_calendar",
]
