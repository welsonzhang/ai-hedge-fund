"""Classic pivot distance — OHLC-only (Futu-safe).

Pivot = (H+L+C)/3 of prior bar; long when (pivot − close) / close is *above*
a floor (trading below yesterday's pivot = washout), distinct from
bollinger_z, sma_distance, and close_percentile.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class PivotModel(QuantModel):
    """Long-only below-pivot washout."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        min_bars: int = 10,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.03,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "pivot"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._min_bars + 5
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, 3):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        prev = bars[-2]
        cur = bars[-1]
        h = float(getattr(prev, "high", prev.close) or prev.close)
        l = float(getattr(prev, "low", prev.close) or prev.close)
        c_prev = float(prev.close)
        pivot = (h + l + c_prev) / 3.0
        c = float(cur.close)
        if c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_close"},
            )
        dist = (pivot - c) / c  # positive when close below pivot
        if dist < self._min_dist:
            hard = 0.0
        else:
            hard = min(1.0, (dist - self._min_dist) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "dist": dist,
                "pivot": pivot,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
            },
        )
