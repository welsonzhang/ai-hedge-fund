"""CPCV split helpers."""

from hedge_fund.validation.cpcv import (
    assign_groups,
    combinatorial_test_sets,
    iter_cpcv_paths,
    purged_masks,
)


def test_assign_groups_contiguous_and_complete():
    groups = assign_groups(10, 4)
    assert len(groups) == 10
    assert set(groups) == {0, 1, 2, 3}
    # Contiguous: each group appears as one block.
    seen = []
    for g in groups:
        if not seen or seen[-1] != g:
            seen.append(g)
    assert seen == sorted(set(groups))


def test_combinatorial_count():
    assert len(combinatorial_test_sets(5, 2)) == 10
    assert len(combinatorial_test_sets(5, 1)) == 5


def test_purge_drops_pre_test_train_samples():
    groups = [0, 0, 0, 1, 1, 1]
    train, test = purged_masks(groups, frozenset({1}), purge=1, embargo=0)
    assert test == [False, False, False, True, True, True]
    # last train sample before test purged
    assert train == [True, True, False, False, False, False]


def test_iter_paths_cover_all_combos():
    paths = list(iter_cpcv_paths(20, n_groups=4, n_test_groups=2, purge=0, embargo=0))
    assert len(paths) == 6
    for test_groups, is_train, is_test in paths:
        assert len(is_train) == len(is_test) == 20
        assert any(is_train) and any(is_test)
        assert not any(tr and te for tr, te in zip(is_train, is_test))
        assert test_groups
