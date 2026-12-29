"""Return z-score — OHLC only (Futu-safe).

z = (r − μ) / σ over lookback of log returns. Long when z is *below* a
ceiling (washed-out return), distinct from bollinger_z (price z vs MA) and
fisher (range-normalized transform).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log, sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class RetZModel(QuantModel):
    """Long-only return z-score oversold strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 25,
        tilt: float = 0.5,
        max_z: float = 0.0,
        scale: float = 1.5,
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
        self._max_z = max_z
        self._scale = scale

    @property
    def name(self) -> str:
        return "ret_z"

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
        closes = [float(b.close) for b in bars]
        if any(c <= 0 for c in closes[-self._lookback_days - 1 :]):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        rets = [
            log(closes[i] / closes[i - 1])
            for i in range(len(closes) - self._lookback_days, len(closes))
        ]
        mu = sum(rets) / len(rets)
        var = sum((r - mu) ** 2 for r in rets) / max(1, len(rets) - 1)
        sigma = sqrt(max(0.0, var))
        if sigma <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat"},
            )
        z = (rets[-1] - mu) / sigma
        if z > self._max_z:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_z - z) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "z": z,
                "hard": hard,
                "tilt": self._tilt,
                "max_z": self._max_z,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
