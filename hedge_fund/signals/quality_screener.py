"""Rule-based quality ranker using point-in-time financial metrics."""

from __future__ import annotations

from dataclasses import dataclass

from hedge_fund.data.models import FinancialMetrics
from hedge_fund.data.protocol import DataClient

_METRICS_LIMIT = 4
_METRICS_PERIOD = "annual"


@dataclass(frozen=True)
class QualityCandidate:
    ticker: str
    score: float
    metrics: dict[str, float | None]


def screen_quality(
    data: DataClient,
    universe: list[str],
    as_of: str,
    *,
    top_n: int = 20,
    pe_cap: float | None = 80.0,
) -> list[QualityCandidate]:
    """Rank *universe* by quality using PIT ``get_financial_metrics`` only."""
    candidates: list[QualityCandidate] = []
    for ticker in universe:
        rows = data.get_financial_metrics(
            ticker, as_of, period=_METRICS_PERIOD, limit=_METRICS_LIMIT,
        )
        if not rows:
            continue
        latest = rows[0]
        if _exclude_negative_earnings(latest):
            continue
        if pe_cap is not None:
            pe = latest.price_to_earnings_ratio
            if pe is not None and pe > pe_cap:
                continue
        scored = _score(rows)
        if scored is None:
            continue
        growth = _growth_for_metrics(latest, rows)
        candidates.append(
            QualityCandidate(
                ticker=ticker,
                score=scored,
                metrics={
                    "return_on_equity": latest.return_on_equity,
                    "net_margin": latest.net_margin,
                    "revenue_growth": growth,
                    "price_to_earnings_ratio": latest.price_to_earnings_ratio,
                    "earnings_per_share": latest.earnings_per_share,
                },
            )
        )
    candidates.sort(key=lambda c: (-c.score, c.ticker))
    return candidates[:top_n]


def _exclude_negative_earnings(row: FinancialMetrics) -> bool:
    if row.net_margin is not None and row.net_margin < 0:
        return True
    if row.earnings_per_share is not None and row.earnings_per_share < 0:
        return True
    if row.return_on_equity is not None and row.return_on_equity < 0:
        return True
    return False


def _score(rows: list[FinancialMetrics]) -> float | None:
    latest = rows[0]
    if latest.return_on_equity is not None:
        return latest.return_on_equity
    margin = latest.net_margin
    growth = _growth_for_metrics(latest, rows)
    parts = [x for x in (margin, growth) if x is not None]
    if not parts:
        return None
    return sum(parts) / len(parts)


def _growth_for_metrics(
    latest: FinancialMetrics,
    rows: list[FinancialMetrics],
) -> float | None:
    if latest.revenue_growth is not None:
        return latest.revenue_growth
    if len(rows) < 2:
        return None
    newer, older = rows[0], rows[1]
    eps_n, eps_o = newer.earnings_per_share, older.earnings_per_share
    if eps_n is None or eps_o is None or eps_o == 0:
        return None
    return (eps_n - eps_o) / abs(eps_o)