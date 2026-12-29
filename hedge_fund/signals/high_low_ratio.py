"""High/low range ratio momentum — OHLC-only (Futu-safe).

score = close / sma(high) - close / sma(low) over lookback (near highs, away from lows).
Long when score exceeds a floor. Distinct from close_percentile, donchian,
price_channel, and closing_strength.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class HighLowRatioModel(QuantModel):
    """Long-only strength near highs vs lows."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_score: float = 0.02,
        scale: float = 0.08,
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
        self._min_score = min_score
        self._scale = scale

    @property
    def name(self) -> str:
        return "high_low_ratio"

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
        highs = [float(b.high) for b in window]
        lows = [float(b.low) for b in window]
        close = float(window[-1].close)
        mean_h = sum(highs) / len(highs)
        mean_l = sum(lows) / len(lows)
        if mean_h <= 1e-12 or mean_l <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_hl"},
            )
        score = close / mean_l - close / mean_h
        if score <= self._min_score:
            hard = 0.0
        else:
            hard = min(1.0, (score - self._min_score) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "hl_score": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_score": self._min_score,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
