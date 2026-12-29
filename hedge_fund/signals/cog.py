"""Ehlers Center of Gravity — OHLC-only (Futu-safe).

CG = −Σ(i·price_i) / Σ(price_i) over lookback (1-indexed from newest). Long
when CG is *below* a ceiling (prices clustered toward older bars = washout),
distinct from fisher, laguerre, DPO, and sma_distance.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class CogModel(QuantModel):
    """Long-only Center of Gravity oversold."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 10,
        min_bars: int = 20,
        tilt: float = 0.5,
        max_cg: float = -3.0,
        scale: float = 2.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 3:
            raise ValueError("lookback_days must be >= 3")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_cg = max_cg
        self._scale = scale

    @property
    def name(self) -> str:
        return "cog"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 5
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
        window = [float(b.close) for b in bars[-self._lookback_days :]]
        # Newest first for CG indexing (i=1 is most recent)
        rev = list(reversed(window))
        num = sum((i + 1) * p for i, p in enumerate(rev))
        den = sum(rev)
        if den < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_sum"},
            )
        cg = -num / den
        if cg > self._max_cg:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_cg - cg) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cg": cg,
                "hard": hard,
                "tilt": self._tilt,
                "max_cg": self._max_cg,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
