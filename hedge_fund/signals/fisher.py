"""Fisher Transform — OHLC only (Futu-safe).

Normalize mid-price into (−1,1) over lookback, then Fisher =
0.5·ln((1+x)/(1−x)), optionally EMA-smoothed. Long when Fisher is *below*
a ceiling (washed-out / turning-up zone), distinct from stochastic
(range %K) and bollinger_z (z-score).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class FisherModel(QuantModel):
    """Long-only Fisher Transform oversold strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 10,
        min_bars: int = 20,
        tilt: float = 0.5,
        max_fisher: float = 0.0,
        scale: float = 2.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_fisher = max_fisher
        self._scale = scale

    @property
    def name(self) -> str:
        return "fisher"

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
        mids = []
        for b in bars:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            if h <= 0 or l <= 0:
                continue
            mids.append(0.5 * (h + l))
        if len(mids) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_mids"},
            )
        window = mids[-self._lookback_days :]
        lo, hi = min(window), max(window)
        span = hi - lo
        if span <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_range"},
            )
        x = 2.0 * (window[-1] - lo) / span - 1.0
        x = max(-0.999, min(0.999, x))
        fisher = 0.5 * log((1.0 + x) / (1.0 - x))
        if fisher > self._max_fisher:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_fisher - fisher) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "fisher": fisher,
                "x": x,
                "hard": hard,
                "tilt": self._tilt,
                "max_fisher": self._max_fisher,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
