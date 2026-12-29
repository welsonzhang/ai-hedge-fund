"""Percent-rank of N-day return — OHLC-only (Futu-safe).

Ranks the latest lookback return among the trailing history window.
Long when that percentile is *above* a floor, distinct from ret_z,
roc, close_percentile, and momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _percent_rank(closes: list[float], ret_days: int, hist: int) -> float | None:
    need = ret_days + hist + 1
    if ret_days < 1 or hist < 5 or len(closes) < need:
        return None
    rets = []
    for i in range(ret_days, len(closes)):
        prev = closes[i - ret_days]
        if prev < 1e-12:
            continue
        rets.append((closes[i] - prev) / prev)
    if len(rets) < hist:
        return None
    window = rets[-hist:]
    last = window[-1]
    below = sum(1 for r in window if r <= last)
    return below / len(window)


class PercentRankModel(QuantModel):
    """Long-only percent-rank of return strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        hist_days: int = 252,
        min_bars: int = 280,
        tilt: float = 0.5,
        min_rank: float = 0.5,
        scale: float = 0.4,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 1 or hist_days < 5:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._hist_days = hist_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_rank = min_rank
        self._scale = scale

    @property
    def name(self) -> str:
        return "percent_rank"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + self._hist_days + 10
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        closes = [float(b.close) for b in bars]
        rank = _percent_rank(closes, self._lookback_days, self._hist_days)
        if rank is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "rank_undefined"},
            )
        if rank < self._min_rank:
            hard = 0.0
        else:
            hard = min(1.0, (rank - self._min_rank) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "rank": rank,
                "hard": hard,
                "tilt": self._tilt,
                "min_rank": self._min_rank,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "hist_days": self._hist_days,
            },
        )
