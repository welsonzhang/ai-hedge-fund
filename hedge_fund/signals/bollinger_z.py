"""Bollinger z-score stretch — OHLC only (Futu-safe).

Long when close sits above the lookback mean by a positive z-score
(trend continuation / upper-band stretch). Distinct from mean_reversion
(which overweights losers) and from Donchian/ATR (channel / range expansion).
"""

from __future__ import annotations

import math
from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class BollingerZModel(QuantModel):
    """Long-only positive z-score of close vs rolling mean/std."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 20,
        tilt: float = 0.5,
        scale: float = 2.0,
        min_z: float = 0.0,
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
        self._scale = scale
        self._min_z = min_z

    @property
    def name(self) -> str:
        return "bollinger_z"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days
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
        closes = [float(b.close) for b in bars[-need:]]
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        mean = sum(closes) / len(closes)
        var = sum((c - mean) ** 2 for c in closes) / len(closes)
        std = math.sqrt(var)
        last = closes[-1]
        if std < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_window", "mean": mean},
            )
        z = (last - mean) / std
        if z < self._min_z:
            hard = 0.0
        else:
            hard = min(1.0, max(0.0, z / self._scale))
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "z": z,
                "mean": mean,
                "std": std,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
                "min_z": self._min_z,
            },
        )
