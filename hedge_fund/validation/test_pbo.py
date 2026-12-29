"""PBO calculations."""

from hedge_fund.validation.pbo import (
    pbo_from_score_matrix,
    probability_of_backtest_overfitting,
    rank_descending,
    relative_oos_rank,
)


def test_rank_descending():
    assert rank_descending([0.1, 0.5, 0.3]) == [3, 1, 2]


def test_relative_oos_rank_best_stays_best():
    # Trial 1 best IS and best OOS → ω = 0
    assert relative_oos_rank([1.0, 0.0, 0.5], [2.0, 0.1, 0.5]) == 0.0


def test_relative_oos_rank_best_is_worst_oos():
    # Trial 0 best IS, worst OOS among 3 → ω = 1
    assert relative_oos_rank([3.0, 2.0, 1.0], [0.0, 1.0, 2.0]) == 1.0


def test_pbo_all_overfit():
    # Every path: IS winner is OOS loser
    is_m = [[3.0, 1.0], [2.0, 0.0]]
    oos_m = [[0.0, 1.0], [0.1, 2.0]]
    assert pbo_from_score_matrix(is_m, oos_m) == 1.0


def test_pbo_none_overfit():
    is_m = [[3.0, 1.0], [2.0, 0.0]]
    oos_m = [[2.0, 0.0], [1.5, 0.1]]
    assert probability_of_backtest_overfitting([0.0, 0.0]) == 0.0
    assert pbo_from_score_matrix(is_m, oos_m) == 0.0
