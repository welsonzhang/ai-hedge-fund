"""Return acceleration — OHLC only (Futu-safe).

Conviction rises when the second half of the lookback window outpaces the
first half (positive return acceleration). Distinct from plain momentum
(which only uses full-window return) and residual_momentum (beta-hedged).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class ReturnAccelModel(QuantModel):
    """Long-only second-half vs first-half return acceleration."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 20,
        tilt: float = 0.5,
        scale: float = 0.10,
        require_positive_accel: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 4:
            raise ValueError("lookback_days must be >= 4")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._require_positive_accel = require_positive_accel

    @property
    def name(self) -> str:
        return "return_accel"

    @staticmethod
    def _seg_return(closes: list[float]) -> float | None:
        if len(closes) < 2 or closes[0] <= 0 or closes[-1] <= 0:
            return None
        return closes[-1] / closes[0] - 1.0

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
        mid = len(closes) // 2
        first = self._seg_return(closes[: mid + 1])
        second = self._seg_return(closes[mid:])
        if first is None or second is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        accel = second - first
        if self._require_positive_accel and accel <= 0:
            hard = 0.0
        else:
            hard = min(1.0, max(0.0, abs(accel) / self._scale))
            if accel < 0:
                hard = 0.0
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "first_ret": first,
                "second_ret": second,
                "accel": accel,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
            },
        )
