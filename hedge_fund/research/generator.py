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
) -> list[FundSpec]:
    """Wrap each generated strategy in a one-sleeve ``FundSpec`` candidate."""
    strategies = generate_strategies(analysts, modes=modes, param_grid=param_grid)
    specs: list[FundSpec] = []
    for strategy in strategies:
        specs.append(
            FundSpec(
                schema_version=2,
                name=f"gen-{strategy.name}"[:64],
                strategies=[strategy],
                risk={"max_position_pct": 0.25, "max_gross_exposure": 1.0, "max_drawdown_pct": max_drawdown_pct},
                capital=capital,
                rebalance="weekly",
                benchmark="SPY",
            )
        )
    return specs
