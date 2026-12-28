"""Validation gate: Combinatorial Purged CV (CPCV) and Probability of Backtest Overfitting (PBO)."""

from hedge_fund.validation.gate import GateReport, TrialCurve, run_validation_gate
from hedge_fund.validation.pbo import probability_of_backtest_overfitting
from hedge_fund.validation.cpcv import iter_cpcv_paths

__all__ = [
    "GateReport",
    "TrialCurve",
    "run_validation_gate",
    "probability_of_backtest_overfitting",
    "iter_cpcv_paths",
]
