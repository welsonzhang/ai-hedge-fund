"""Combinatorial purged cross-validation (CPCV) helpers.

Splits a contiguous time index into ``n_groups`` sequential blocks, then
enumerates every way to pick ``n_test_groups`` blocks as the out-of-sample
path. Optional purge/embargo drop borderline samples between train and test
so labels that depend on a lookback/horizon do not leak (Lopez de Prado).
"""

from __future__ import annotations

from itertools import combinations
from typing import Iterator


def assign_groups(n_samples: int, n_groups: int) -> list[int]:
    """Map each sample index to a group id in ``0 .. n_groups-1`` (contiguous)."""
    if n_samples <= 0:
        raise ValueError("n_samples must be positive")
    if n_groups < 2:
        raise ValueError("n_groups must be >= 2")
    if n_groups > n_samples:
        raise ValueError("n_groups cannot exceed n_samples")
    # Nearly equal contiguous blocks.
    base, rem = divmod(n_samples, n_groups)
    groups: list[int] = []
    for g in range(n_groups):
        size = base + (1 if g < rem else 0)
        groups.extend([g] * size)
    return groups


def combinatorial_test_sets(n_groups: int, n_test_groups: int) -> list[frozenset[int]]:
    """Every combination of ``n_test_groups`` group ids used as the OOS path."""
    if n_test_groups < 1 or n_test_groups >= n_groups:
        raise ValueError("need 1 <= n_test_groups < n_groups")
    return [frozenset(combo) for combo in combinations(range(n_groups), n_test_groups)]


def purged_masks(
    groups: list[int],
    test_groups: frozenset[int],
    *,
    purge: int = 0,
    embargo: int = 0,
) -> tuple[list[bool], list[bool]]:
    """Return (is_train, is_test) masks with purge before test and embargo after.

    ``purge`` drops the last ``purge`` train samples immediately before a test
    block; ``embargo`` drops the first ``embargo`` samples immediately after.
    Samples in neither mask are discarded for that path.
    """
    if purge < 0 or embargo < 0:
        raise ValueError("purge and embargo must be >= 0")
    n = len(groups)
    is_test = [groups[i] in test_groups for i in range(n)]
    is_train = [not t for t in is_test]

    if purge or embargo:
        # Walk boundaries: when entering/leaving a test region.
        for i in range(n):
            if is_test[i]:
                for j in range(max(0, i - purge), i):
                    is_train[j] = False
                for j in range(i + 1, min(n, i + 1 + embargo)):
                    if not is_test[j]:
                        is_train[j] = False
    return is_train, is_test


def iter_cpcv_paths(
    n_samples: int,
    *,
    n_groups: int = 5,
    n_test_groups: int = 2,
    purge: int = 0,
    embargo: int = 0,
) -> Iterator[tuple[frozenset[int], list[bool], list[bool]]]:
    """Yield ``(test_groups, is_train, is_test)`` for every CPCV path."""
    groups = assign_groups(n_samples, n_groups)
    for test_groups in combinatorial_test_sets(n_groups, n_test_groups):
        yield test_groups, *purged_masks(groups, test_groups, purge=purge, embargo=embargo)
