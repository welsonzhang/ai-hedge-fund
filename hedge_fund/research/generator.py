"""Compose candidate strategies from analysts × blend modes × param grids.

Educational research helper — outputs ``StrategySpec`` / ``FundSpec`` objects
the validation gate or ``aihf research generate`` can materialize as YAML.
Does not place trades.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Iterable

from hedge_fund.fund.spec import BlendPolicy, FundSpec, ModelSpec, StrategySpec
from hedge_fund.signals import ALPHA_MODEL_REGISTRY, get_investment_approach


def _default_mode(analyst: str) -> str:
    approach = get_investment_approach(analyst)
    if approach == "long_only":
        return "long_only"
    return "long_short"


def generate_strategies(
    analysts: Iterable[str],
    *,
    modes: Iterable[str] | None = None,
    param_grid: dict[str, list[dict[str, Any]]] | None = None,
) -> list[StrategySpec]:
    """One single-analyst strategy per (analyst, mode, params) combination.

    Unknown analysts raise ``ValueError``. Empty ``param_grid`` entry → one
    strategy with default constructor params.
    """
    names = list(analysts)
    if not names:
        raise ValueError("need at least one analyst")
    for name in names:
        if name not in ALPHA_MODEL_REGISTRY:
            raise ValueError(f"unknown analyst {name!r}")

    out: list[StrategySpec] = []
    for name in names:
        mode_list = list(modes) if modes is not None else [_default_mode(name)]
        param_list = (param_grid or {}).get(name) or [{}]
        for mode, params in product(mode_list, param_list):
            slug = name
            if params:
                slug = name + "_" + "_".join(f"{k}{v}" for k, v in sorted(params.items()))
            if modes is not None and len(mode_list) > 1:
                slug = f"{slug}_{mode}"
            out.append(
                StrategySpec(
                    name=slug.replace(".", "p")[:64],
                    models=[ModelSpec(name=name, params=dict(params))],
                    blend=BlendPolicy(mode=mode),  # type: ignore[arg-type]
                    weight=1.0,
                )
            )
    return out


def generate_fund_specs(
    analysts: Iterable[str],
    *,
    modes: Iterable[str] | None = None,
    param_grid: dict[str, list[dict[str, Any]]] | None = None,
    capital: float = 1_000_000.0,
    max_drawdown_pct: float = 0.35,
    multi_pod: bool = False,
) -> list[FundSpec]:
    """Wrap generated strategies in ``FundSpec`` candidates.

    Default: one fund per strategy (one sleeve). With ``multi_pod=True``,
    emit a single fund that holds every generated strategy as equal-weight
    sleeves (useful for mom+meanrev / persona-pod books).
    """
    strategies = generate_strategies(analysts, modes=modes, param_grid=param_grid)
    if multi_pod:
        if len(strategies) < 2:
            raise ValueError("multi_pod requires at least two generated strategies")
        name = "gen-multi-" + "-".join(s.models[0].name for s in strategies)
        return [
            FundSpec(
                schema_version=2,
                name=name[:64],
                strategies=strategies,
                risk={
                    "max_position_pct": 0.25,
                    "max_gross_exposure": 1.0,
                    "max_drawdown_pct": max_drawdown_pct,
                },
                capital=capital,
                rebalance="weekly",
                benchmark="SPY",
            )
        ]
    specs: list[FundSpec] = []
    for strategy in strategies:
        specs.append(
            FundSpec(
                schema_version=2,
                name=f"gen-{strategy.name}"[:64],
                strategies=[strategy],
                risk={
                    "max_position_pct": 0.25,
                    "max_gross_exposure": 1.0,
                    "max_drawdown_pct": max_drawdown_pct,
                },
                capital=capital,
                rebalance="weekly",
                benchmark="SPY",
            )
        )
    return specs
