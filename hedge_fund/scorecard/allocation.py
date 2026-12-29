"""The allocator — the second half of the feedback loop.

A multi-manager gives capital to the pods with a record; a quant desk
weights its signals by their IC; both shrink toward the prior while the
record is short. Here both move by one rule, `AllocationPolicy.multiplier`:
a confidence multiplier on the mandate weight, from the t-stat the
scorecard measured. Nothing is stored beyond the decision that used it:
the allocation is derived from the ledger at the point of use, and the
DecisionRecord carries the weights it was made with.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Callable

from hedge_fund.fund import AllocationPolicy, FundSpec
from hedge_fund.pipeline.models import Allocated, AllocationRecord
from hedge_fund.pipeline.session import FundState, SessionRecord
from hedge_fund.scorecard.analysts import score_analysts
from hedge_fund.scorecard.strategies import score_strategies

_log = logging.getLogger(__name__)


def allocate(spec: FundSpec, records: list[SessionRecord], as_of: str) -> AllocationRecord:
    """Every strategy slice and model weight the mandate names, moved by the
    scorecard of *records*. An empty ledger, or a strategy or analyst the
    scorecard has not graded, keeps the mandate's weight. An analyst is
    graded fund-wide, so a persona in two strategies moves the same way in
    both. With ``mode=inverse_vol``, sleeve slices follow ``1/vol`` once
    every sleeve has enough period evidence. ``mode=llm_cio`` uses a rules
    CIO (scorecard + optional DD cut) with an optional LLM overlay."""
    policy = spec.allocation
    if policy is None:
        raise ValueError(f"{spec.name}: the mandate has no allocation policy")
    pods = {s.name: s for s in score_strategies(records)} if records else {}
    analysts = {a.name: a for a in score_analysts(records)} if records else {}
    strategies: dict[str, Allocated] = {}
    models: dict[str, dict[str, Allocated]] = {}
    if policy.mode == "inverse_vol":
        strategies = _inverse_vol_strategies(policy, spec, pods)
    elif policy.mode == "feed_winners":
        strategies = _feed_winners_strategies(policy, spec, pods)
    elif policy.mode == "llm_cio":
        strategies = _llm_cio_strategies(policy, spec, pods)
    else:
        for strategy in spec.strategies:
            pod = pods.get(strategy.name)
            strategies[strategy.name] = _allocated(
                policy, strategy.weight,
                pod.t_stat if pod is not None else None, pod.n_periods if pod is not None else 0,
            )
    for strategy in spec.strategies:
        models[strategy.name] = {}
        for model in strategy.models:
            analyst = analysts.get(model.name)
            models[strategy.name][model.name] = _allocated(
                policy, model.weight,
                analyst.ic_t_stat if analyst is not None else None, analyst.n_dates if analyst is not None else 0,
            )
    return AllocationRecord(as_of=as_of, strategies=strategies, models=models)


def current_allocation(
    spec: FundSpec, state: FundState, session: str, records: Callable[[], list[SessionRecord]],
) -> AllocationRecord | None:
    """The allocation a decision at *session* uses: none when the mandate has
    no policy; the state's when it was scored on the same New York day, so a
    minute fund scores once a day and a daily or weekly fund at every
    decision; otherwise a fresh one from the ledger *records* returns."""
    if spec.allocation is None:
        return None
    if state.allocation is not None and state.allocation.as_of[:10] == session[:10]:
        return state.allocation
    return allocate(spec, records(), session)


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _allocated(policy: AllocationPolicy, mandate: float, t_stat: float | None, n: int) -> Allocated:
    return Allocated(mandate=mandate, t_stat=t_stat, n=n, weight=mandate * policy.multiplier(t_stat, n))


def _freeze_mandates(spec: FundSpec, pods: dict) -> dict[str, Allocated]:
    return {
        s.name: Allocated(
            mandate=s.weight,
            t_stat=(pods[s.name].t_stat if s.name in pods else None),
            n=(pods[s.name].n_periods if s.name in pods else 0),
            weight=s.weight,
        )
        for s in spec.strategies
    }


def _inverse_vol_strategies(
    policy: AllocationPolicy,
    spec: FundSpec,
    pods: dict,
) -> dict[str, Allocated]:
    """Map each sleeve to an inverse-vol weight, or mandate weights if thin."""
    ready: list[tuple[str, float, float, int, float | None]] = []
    for strategy in spec.strategies:
        pod = pods.get(strategy.name)
        n = pod.n_periods if pod is not None else 0
        vol = pod.vol if pod is not None else None
        t_stat = pod.t_stat if pod is not None else None
        if n < policy.min_evidence or vol is None or vol <= 0:
            return _freeze_mandates(spec, pods)
        ready.append((strategy.name, strategy.weight, 1.0 / vol, n, t_stat))
    inv_sum = sum(inv for _, _, inv, _, _ in ready)
    mandate_sum = sum(m for _, m, _, _, _ in ready)
    out: dict[str, Allocated] = {}
    for name, mandate, inv, n, t_stat in ready:
        weight = mandate_sum * (inv / inv_sum) if inv_sum > 0 else mandate
        out[name] = Allocated(mandate=mandate, t_stat=t_stat, n=n, weight=weight)
    return out


def _feed_winners_strategies(
    policy: AllocationPolicy,
    spec: FundSpec,
    pods: dict,
) -> dict[str, Allocated]:
    """Map sleeves to weights proportional to compounded return (floor for losers)."""
    floor_eps = max(policy.floor, 1e-6)
    ready: list[tuple[str, float, float, int, float | None]] = []
    for strategy in spec.strategies:
        pod = pods.get(strategy.name)
        n = pod.n_periods if pod is not None else 0
        if n < policy.min_evidence or pod is None:
            return _freeze_mandates(spec, pods)
        # Positive compounded return feeds the sleeve; non-positive keeps floor_eps.
        score = pod.return_pct if pod.return_pct > 0 else floor_eps
        if (
            policy.cut_drawdown_pct is not None
            and pod.max_drawdown_pct >= policy.cut_drawdown_pct
        ):
            score = floor_eps
        ready.append((strategy.name, strategy.weight, max(score, floor_eps), n, pod.t_stat))
    score_sum = sum(score for _, _, score, _, _ in ready)
    mandate_sum = sum(m for _, m, _, _, _ in ready)
    out: dict[str, Allocated] = {}
    for name, mandate, score, n, t_stat in ready:
        weight = mandate_sum * (score / score_sum) if score_sum > 0 else mandate
        out[name] = Allocated(mandate=mandate, t_stat=t_stat, n=n, weight=weight)
    return out


def _llm_cio_strategies(
    policy: AllocationPolicy,
    spec: FundSpec,
    pods: dict,
) -> dict[str, Allocated]:
    """Rules CIO (scorecard × DD cut) with optional LLM relative-weight overlay."""
    ready: list[tuple[str, float, float, int, float | None]] = []
    for strategy in spec.strategies:
        pod = pods.get(strategy.name)
        n = pod.n_periods if pod is not None else 0
        if n < policy.min_evidence or pod is None:
            return _freeze_mandates(spec, pods)
        t_stat = pod.t_stat
        mult = policy.multiplier(t_stat, n)
        if (
            policy.cut_drawdown_pct is not None
            and pod.max_drawdown_pct >= policy.cut_drawdown_pct
        ):
            mult = policy.floor
        score = max(policy.floor, mult)
        ready.append((strategy.name, strategy.weight, score, n, t_stat))

    overlay = _try_llm_cio_overlay(spec, pods)
    if overlay is not None:
        names = {name for name, _, _, _, _ in ready}
        if names <= set(overlay) and all(overlay[n] > 0 for n in names):
            ov_sum = sum(overlay[n] for n in names)
            mandate_sum = sum(m for _, m, _, _, _ in ready)
            return {
                name: Allocated(
                    mandate=mandate,
                    t_stat=t_stat,
                    n=n,
                    weight=mandate_sum * (overlay[name] / ov_sum),
                )
                for name, mandate, _, n, t_stat in ready
            }

    score_sum = sum(score for _, _, score, _, _ in ready)
    mandate_sum = sum(m for _, m, _, _, _ in ready)
    out: dict[str, Allocated] = {}
    for name, mandate, score, n, t_stat in ready:
        weight = mandate_sum * (score / score_sum) if score_sum > 0 else mandate
        out[name] = Allocated(mandate=mandate, t_stat=t_stat, n=n, weight=weight)
    return out


def _try_llm_cio_overlay(spec: FundSpec, pods: dict) -> dict[str, float] | None:
    """Optional LLM relative weights. Off by default; never raises into allocate."""
    flag = (os.getenv("HEDGE_FUND_LLM_CIO") or "off").strip().lower()
    if flag not in {"1", "on", "true", "yes"}:
        return None
    try:
        from hedge_fund.llm.client import extract_json, make_llm

        model = os.getenv("HEDGE_FUND_LLM_CIO_MODEL") or "llama3.2"
        rows = []
        for strategy in spec.strategies:
            pod = pods.get(strategy.name)
            rows.append(
                {
                    "name": strategy.name,
                    "mandate": strategy.weight,
                    "t_stat": None if pod is None else pod.t_stat,
                    "return_pct": None if pod is None else pod.return_pct,
                    "max_drawdown_pct": None if pod is None else pod.max_drawdown_pct,
                    "n_periods": 0 if pod is None else pod.n_periods,
                }
            )
        system = (
            "You are a multi-pod CIO. Reply with JSON only: "
            "{\"weights\": {\"<name>\": <positive number>, ...}}. "
            "Do not place trades. Prefer higher t_stat / return; penalize deep drawdowns."
        )
        user = f"sleeves={json.dumps(rows)}"
        text = make_llm(model).complete(system, user)
        parsed = extract_json(text)
        weights = parsed.get("weights") if isinstance(parsed, dict) else None
        if not isinstance(weights, dict):
            return None
        out: dict[str, float] = {}
        for name, raw in weights.items():
            try:
                val = float(raw)
            except (TypeError, ValueError):
                return None
            if val <= 0:
                return None
            out[str(name)] = val
        return out or None
    except Exception as exc:  # noqa: BLE001 — CIO must degrade to rules
        _log.warning("llm_cio overlay skipped: %s", exc)
        return None
