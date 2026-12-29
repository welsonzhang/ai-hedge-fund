"""Probability of Backtest Overfitting (PBO) from CPCV IS/OOS score matrices.

Bailey, Borwein, López de Prado, Zhu — PBO is the fraction of CPCV paths where
the strategy that ranks best in-sample underperforms the median out-of-sample.
"""

from __future__ import annotations

from statistics import median


def rank_descending(scores: list[float]) -> list[int]:
    """Return ranks 1..n (1 = best / highest score). Ties: average rank not needed."""
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    ranks = [0] * len(scores)
    for rank, i in enumerate(order, start=1):
        ranks[i] = rank
    return ranks


def relative_oos_rank(is_scores: list[float], oos_scores: list[float]) -> float:
    """OOS rank of the best-IS trial, scaled to ω ∈ [0, 1] (0 = best OOS).

    ω = (r_oos - 1) / (n - 1). High ω means the IS winner did poorly OOS.
    """
    if len(is_scores) != len(oos_scores):
        raise ValueError("is_scores and oos_scores length mismatch")
    n = len(is_scores)
    if n < 2:
        raise ValueError("need at least two trials")
    best_is = max(range(n), key=lambda i: is_scores[i])
    oos_ranks = rank_descending(oos_scores)
    return (oos_ranks[best_is] - 1) / (n - 1)


def probability_of_backtest_overfitting(path_omegas: list[float]) -> float:
    """PBO = share of paths with ω > 0.5 (IS winner below median OOS)."""
    if not path_omegas:
        raise ValueError("need at least one CPCV path")
    return sum(1 for w in path_omegas if w > 0.5) / len(path_omegas)


def pbo_from_score_matrix(is_matrix: list[list[float]], oos_matrix: list[list[float]]) -> float:
    """``is_matrix[path][trial]`` / ``oos_matrix[path][trial]`` → PBO."""
    if len(is_matrix) != len(oos_matrix):
        raise ValueError("path count mismatch")
    omegas = [relative_oos_rank(is_s, oos_s) for is_s, oos_s in zip(is_matrix, oos_matrix)]
    return probability_of_backtest_overfitting(omegas)


def median_oos_of_is_winner(is_matrix: list[list[float]], oos_matrix: list[list[float]]) -> float:
    """Median OOS score of the IS-best trial across paths (diagnostic)."""
    vals = []
    for is_s, oos_s in zip(is_matrix, oos_matrix):
        best = max(range(len(is_s)), key=lambda i: is_s[i])
        vals.append(oos_s[best])
    return float(median(vals))
