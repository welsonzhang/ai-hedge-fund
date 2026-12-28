"""Structurally distinct validation trials (not micro-tilt collinear grids).

A PBO estimate is only informative when candidate equity curves differ in
construction (lookback, extreme tilt, alternate alpha). Near-identical tilts
inflate PBO without saying the champion is fake — see docs/rsi/lessons.md.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Iterable, Literal

TrialKind = Literal[
    "momentum",
    "quality_hold",
    "mean_reversion",
    "residual_momentum",
    "pair_distance",
]


@dataclass(frozen=True)
class DistinctTrialSpec:
    """One candidate for the distinct PBO grid."""

    name: str
    kind: TrialKind
    lookback_days: int | None = None
    tilt: float | None = None
    rebalance: str = "weekly"
    halflife_days: float | None = None
    scale: float | None = None


# Default grid: champion + lookback extremes + EW/hard poles + alternate alphas.
# Deliberately avoids {0.3, 0.5, 0.7} micro-tilts that share one equity curve.
DEFAULT_DISTINCT_TRIALS: tuple[DistinctTrialSpec, ...] = (
    # PBO arms stay single-sleeve; live champ sim-1m.yaml is the dual book.
    DistinctTrialSpec(
        "residual_momentum_monthly_ewm100_scale30",
        "residual_momentum",
        lookback_days=120,
        tilt=1.0,
        rebalance="monthly",
        halflife_days=100,
        scale=0.30,
    ),
    DistinctTrialSpec(
        "momentum_monthly_ewm100_scale30",
        "momentum",
        lookback_days=120,
        tilt=1.0,
        rebalance="monthly",
        halflife_days=100,
        scale=0.30,
    ),
    DistinctTrialSpec(
        "residual_momentum_monthly_ewm80_scale30",
        "residual_momentum",
        lookback_days=120,
        tilt=1.0,
        rebalance="monthly",
        halflife_days=80,
        scale=0.30,
    ),
    DistinctTrialSpec(
        "residual_momentum_monthly_ewm80_scale25",
        "residual_momentum",
        lookback_days=120,
        tilt=1.0,
        rebalance="monthly",
        halflife_days=80,
        scale=0.25,
    ),
    DistinctTrialSpec(
        "residual_momentum_monthly_ewm80_tilt1.0",
        "residual_momentum",
        lookback_days=120,
        tilt=1.0,
        rebalance="monthly",
        halflife_days=80,
    ),
    DistinctTrialSpec(
        "residual_momentum_monthly_ewm60_tilt1.0",
        "residual_momentum",
        lookback_days=120,
        tilt=1.0,
        rebalance="monthly",
        halflife_days=60,
    ),
    DistinctTrialSpec(
        "residual_momentum_monthly_tilt1.0",
        "residual_momentum",
        lookback_days=120,
        tilt=1.0,
        rebalance="monthly",
    ),
    DistinctTrialSpec(
        "residual_momentum_monthly_tilt0.7",
        "residual_momentum",
        lookback_days=120,
        tilt=0.7,
        rebalance="monthly",
    ),
    DistinctTrialSpec(
        "residual_momentum_monthly_tilt0.5",
        "residual_momentum",
        lookback_days=120,
        tilt=0.5,
        rebalance="monthly",
    ),
    DistinctTrialSpec("residual_momentum_weekly", "residual_momentum", lookback_days=120, tilt=0.5),
    DistinctTrialSpec("residual_momentum_lb60", "residual_momentum", lookback_days=60, tilt=0.5),
    DistinctTrialSpec("mom_lb60_tilt0.5", "momentum", lookback_days=60, tilt=0.5),
    DistinctTrialSpec("mom_lb120_tilt0.5", "momentum", lookback_days=120, tilt=0.5),
    DistinctTrialSpec("mom_lb252_tilt0.5", "momentum", lookback_days=252, tilt=0.5),
    DistinctTrialSpec("mom_lb120_tilt0.0", "momentum", lookback_days=120, tilt=0.0),
    DistinctTrialSpec("mom_lb120_tilt1.0", "momentum", lookback_days=120, tilt=1.0),
    DistinctTrialSpec("mean_reversion_5d", "mean_reversion", lookback_days=5, tilt=0.5),
    DistinctTrialSpec("pair_distance_20d", "pair_distance", lookback_days=20, tilt=0.5),
    DistinctTrialSpec("quality_hold_q", "quality_hold", rebalance="quarterly"),
)

DEFAULT_CHAMPION = "residual_momentum_monthly_ewm100_scale30"


def specs_to_dicts(specs: Iterable[DistinctTrialSpec] = DEFAULT_DISTINCT_TRIALS) -> list[dict[str, Any]]:
    return [asdict(s) for s in specs]


def assert_structurally_distinct(specs: Iterable[DistinctTrialSpec]) -> None:
    """Reject grids that only sweep micro-tilts at a fixed lookback."""
    items = list(specs)
    if len(items) < 3:
        raise ValueError("need at least 3 trials for a meaningful PBO grid")
    names = [s.name for s in items]
    if len(set(names)) != len(names):
        raise ValueError("trial names must be unique")
    mom = [s for s in items if s.kind == "momentum"]
    if not mom:
        return
    lookbacks = {s.lookback_days for s in mom}
    kinds = {s.kind for s in items}
    tilts = {s.tilt for s in mom}
    # Pass if lookbacks vary, an alternate alpha is present, or tilts span
    # the full [0, 1] poles (not a dense interior micro-grid alone).
    poles = 0.0 in tilts and 1.0 in tilts
    if len(lookbacks) >= 2 or len(kinds) >= 2 or poles:
        return
    raise ValueError(
        "grid looks collinear (single lookback, no alternate alpha, no EW/hard poles); "
        "widen trials before trusting PBO"
    )
