"""Equal-weight long-only quality hold: Top-N screener winners, quarterly cache."""

from __future__ import annotations

from hedge_fund.data.protocol import DataClient
from hedge_fund.llm.cursor_veto import apply_veto, cursor_veto_decision, quality_llm_is_cursor
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel
from hedge_fund.signals.quality_screener import screen_quality


def _quarter_key(date: str) -> str:
    year, month, *_ = date.split("-")
    quarter = (int(month) - 1) // 3 + 1
    return f"{year}-Q{quarter}"


class QualityHoldModel(QuantModel):
    """Long the quality screener's accepted set; abstain otherwise.

    ``predict`` re-screens the universe once per calendar quarter and caches
    the accepted tickers on the instance so per-ticker calls share one pass.
    """

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        universe: list[str] | None = None,
        *,
        top_n: int = 20,
        use_cursor_veto: bool = False,
    ) -> None:
        self._universe = list(universe or [])
        self._top_n = top_n
        self._use_cursor_veto = use_cursor_veto or quality_llm_is_cursor()
        self._accepted_by_quarter: dict[str, list[str]] = {}
        self._last_accepted: list[str] = []

    def set_universe(self, tickers: list[str]) -> None:
        """Fix the investable list for screening (e.g. from a backtest or paper run)."""
        self._universe = list(tickers)

    @property
    def name(self) -> str:
        return "quality_hold"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        accepted = self._accepted_for(date, data_client)
        if ticker in accepted:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=1.0,
            )
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=0.0,
            metadata={"abstained": True},
        )

    def _accepted_for(self, date: str, data_client: DataClient) -> list[str]:
        key = _quarter_key(date)
        cached = self._accepted_by_quarter.get(key)
        if cached is not None:
            return cached
        candidates = screen_quality(
            data_client, self._universe, date, top_n=self._top_n,
        )
        proposed = [c.ticker for c in candidates]
        if self._use_cursor_veto:
            metrics = {c.ticker: c.metrics for c in candidates}
            decision = cursor_veto_decision(
                self._last_accepted,
                proposed,
                candidate_metrics=metrics,
                date=date,
            )
            accepted = apply_veto(
                self._last_accepted, proposed, decision=decision,
            )
        else:
            accepted = proposed
        self._accepted_by_quarter[key] = accepted
        self._last_accepted = accepted
        return accepted
