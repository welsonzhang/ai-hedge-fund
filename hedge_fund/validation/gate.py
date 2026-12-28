"""Validation gate: run CPCV across trials and report PBO + OOS beat rates."""

from __future__ import annotations

from dataclasses import dataclass

from hedge_fund.validation.cpcv import iter_cpcv_paths
from hedge_fund.validation.pbo import pbo_from_score_matrix, relative_oos_rank
from hedge_fund.validation.returns import daily_returns, masked_returns, sharpe_ratio, total_return


@dataclass(frozen=True)
class TrialCurve:
    """One candidate strategy's equity curve (same dates for every trial)."""

    name: str
    nav: list[float]
    benchmark_nav: list[float]


@dataclass(frozen=True)
class GateReport:
    trial_names: list[str]
    n_groups: int
    n_test_groups: int
    n_paths: int
    pbo: float
    path_omegas: list[float]
    # For the champion trial (first name match / selected): fraction of paths
    # where its OOS total return beats the benchmark OOS total return.
    champion: str
    champion_oos_beat_rate: float
    champion_oos_excess_median: float


def _aligned_returns(trials: list[TrialCurve]) -> tuple[list[list[float]], list[float]]:
    if not trials:
        raise ValueError("need at least one trial")
    n = len(trials[0].nav)
    if n < 3:
        raise ValueError("NAV series too short")
    for t in trials:
        if len(t.nav) != n or len(t.benchmark_nav) != n:
            raise ValueError("all trials must share NAV / benchmark length")
    fund = [daily_returns(t.nav) for t in trials]
    bench = daily_returns(trials[0].benchmark_nav)
    return fund, bench


def run_validation_gate(
    trials: list[TrialCurve],
    *,
    champion: str | None = None,
    n_groups: int = 5,
    n_test_groups: int = 2,
    purge: int = 5,
    embargo: int = 5,
) -> GateReport:
    """Score each trial by IS/OOS Sharpe on every CPCV path; compute PBO.

    Also reports how often ``champion`` beats the benchmark on OOS total return.
    """
    names = [t.name for t in trials]
    if len(set(names)) != len(names):
        raise ValueError("trial names must be unique")
    champ = champion or names[0]
    if champ not in names:
        raise ValueError(f"champion {champ!r} not in trials")
    champ_i = names.index(champ)

    fund_rets, bench_rets = _aligned_returns(trials)
    n_ret = len(bench_rets)
    is_matrix: list[list[float]] = []
    oos_matrix: list[list[float]] = []
    omegas: list[float] = []
    champ_beats = 0
    champ_excess: list[float] = []

    for _test_groups, is_train, is_test in iter_cpcv_paths(
        n_ret, n_groups=n_groups, n_test_groups=n_test_groups, purge=purge, embargo=embargo
    ):
        # masks are over return indices (n_ret), not NAV.
        is_scores = [sharpe_ratio(masked_returns(rets, [False] + is_train)) for rets in fund_rets]
        oos_scores = [sharpe_ratio(masked_returns(rets, [False] + is_test)) for rets in fund_rets]
        is_matrix.append(is_scores)
        oos_matrix.append(oos_scores)
        omegas.append(relative_oos_rank(is_scores, oos_scores))

        oos_fund = total_return(masked_returns(fund_rets[champ_i], [False] + is_test))
        oos_bench = total_return(masked_returns(bench_rets, [False] + is_test))
        excess = oos_fund - oos_bench
        champ_excess.append(excess)
        if excess > 0:
            champ_beats += 1

    n_paths = len(omegas)
    from statistics import median

    return GateReport(
        trial_names=names,
        n_groups=n_groups,
        n_test_groups=n_test_groups,
        n_paths=n_paths,
        pbo=pbo_from_score_matrix(is_matrix, oos_matrix),
        path_omegas=omegas,
        champion=champ,
        champion_oos_beat_rate=champ_beats / n_paths,
        champion_oos_excess_median=float(median(champ_excess)),
    )
