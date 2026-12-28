"""NAV → return helpers used by the validation gate."""

from __future__ import annotations

from math import sqrt


def daily_returns(nav: list[float]) -> list[float]:
    """Simple returns between consecutive NAV points; length ``len(nav) - 1``."""
    if len(nav) < 2:
        raise ValueError("need at least two NAV points")
    out: list[float] = []
    for i in range(1, len(nav)):
        prev = nav[i - 1]
        if prev <= 0:
            raise ValueError("NAV must be positive")
        out.append(nav[i] / prev - 1.0)
    return out


def total_return(returns: list[float]) -> float:
    nav = 1.0
    for r in returns:
        nav *= 1.0 + r
    return nav - 1.0


def sharpe_ratio(returns: list[float], *, periods_per_year: float = 252.0) -> float:
    """Annualized Sharpe with zero risk-free rate; 0.0 if variance is zero."""
    if not returns:
        return 0.0
    mu = sum(returns) / len(returns)
    var = sum((r - mu) ** 2 for r in returns) / len(returns)
    if var <= 0:
        return 0.0
    return (mu / sqrt(var)) * sqrt(periods_per_year)


def masked_returns(returns: list[float], mask: list[bool]) -> list[float]:
    """Pick returns whose *ending* index is True in ``mask`` aligned to NAV days.

    ``mask`` is length ``len(returns) + 1`` (NAV length). A return from day i-1→i
    is kept when ``mask[i]`` is True (the observation date is in the set).
    """
    if len(mask) != len(returns) + 1:
        raise ValueError("mask must be one longer than returns (NAV length)")
    return [returns[i] for i in range(len(returns)) if mask[i + 1]]
