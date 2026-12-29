"""Return skewness tilt — OHLC-only (Futu-safe).

Long when lookback return skewness is *above* a floor (positive-skew
continuation), distinct from ret_z, hv_rank, and mean_reversion.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _skewness(returns: list[float]) -> float | None:
    n = len(returns)
    if n < 8:
        return None
    mean = sum(returns) / n
    m2 = sum((r - mean) ** 2 for r in returns) / n
    m3 = sum((r - mean) ** 3 for r in returns) / n
    if m2 < 1e-18:
        return None
    return m3 / (m2 ** 1.5)


class SkewModel(QuantModel):
    """Long-only positive return-skewness strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_skew: float = 0.0,
        scale: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 8:
            raise ValueError("lookback_days must be >= 8")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_skew = min_skew
        self._scale = scale

    @property
    def name(self) -> str:
        return "skew"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 10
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
        rets = []
        for i in range(1, len(closes)):
            if closes[i - 1] < 1e-12:
                continue
            rets.append(closes[i] / closes[i - 1] - 1.0)
        window = rets[-self._lookback_days :]
        sk = _skewness(window)
        if sk is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "skew_undefined"},
            )
        if sk < self._min_skew:
            hard = 0.0
        else:
            hard = min(1.0, (sk - self._min_skew) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "skew": sk,
                "hard": hard,
                "tilt": self._tilt,
                "min_skew": self._min_skew,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
