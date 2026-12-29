"""Average close-location strength — OHLC-only (Futu-safe).

mean(CLV) over lookback, CLV=(2c-h-l)/(h-l). Long when mean CLV exceeds a floor.
Distinct from close_location (single-bar / percentile), net_pressure (VW),
and short_upper_wick.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _mean_clv(highs: list[float], lows: list[float], closes: list[float]) -> float | None:
    n = min(len(highs), len(lows), len(closes))
    if n < 5:
        return None
    total = 0.0
    for i in range(n):
        rng = highs[i] - lows[i]
        if rng <= 1e-12:
            clv = 0.0
        else:
            clv = (2.0 * closes[i] - highs[i] - lows[i]) / rng
        total += clv
    return total / n


class ClosingStrengthModel(QuantModel):
    """Long-only high average CLV strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_clv: float = 0.1,
        scale: float = 0.4,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_clv = min_clv
        self._scale = scale

    @property
    def name(self) -> str:
        return "closing_strength"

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
        window = bars[-self._lookback_days :]
        m = _mean_clv(
            [float(b.high) for b in window],
            [float(b.low) for b in window],
            [float(b.close) for b in window],
        )
        if m is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "clv_undefined"},
            )
        if m <= self._min_clv:
            hard = 0.0
        else:
            hard = min(1.0, (m - self._min_clv) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "mean_clv": m,
                "hard": hard,
                "tilt": self._tilt,
                "min_clv": self._min_clv,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
