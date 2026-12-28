"""Short-horizon mean-reversion alpha — prices only (Futu-safe)."""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel

# Blend pure mean-reversion (1.0) with equal-weight floor (0.0). Default leans
# on the reversion signal but keeps broad exposure so a momentum bull does not
# zero the book when nothing has sold off.
_MEAN_REVERSION_TILT = 0.5


class MeanReversionModel(QuantModel):
    """Long-only short-horizon mean reversion with an equal-weight floor.

    Overweights names with negative lookback returns (sold-off → expect bounce).
    Uses only ``get_prices`` so it runs against Futu OpenD without FD keys.
    """

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        lookback_days: int = 5,
        min_bars: int = 5,
        tilt: float = _MEAN_REVERSION_TILT,
        scale: float = 0.10,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale

    @property
    def name(self) -> str:
        return "mean_reversion"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        start = (date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        window = bars[-self._lookback_days :]
        first, last = window[0].close, window[-1].close
        if first <= 0 or last <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        ret = last / first - 1.0
        # Hard reversion in [0, 1]: only losers get the active sleeve.
        hard = 0.0 if ret >= 0.0 else min(1.0, (-ret) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "lookback_return": ret,
                "bars": len(window),
                "hard": hard,
                "tilt": self._tilt,
            },
        )
