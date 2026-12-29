"""ATR ratio (range expansion) — OHLC only (Futu-safe).

Long when the latest true range exceeds its ATR average (volatility expansion
without requiring proximity to the lookback high). Distinct from atr_breakout
(near-high + expansion) and from donchian (proximity only).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.atr_breakout import AtrBreakoutModel
from hedge_fund.signals.base import QuantModel


class AtrRatioModel(QuantModel):
    """Long-only true-range / ATR expansion strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        atr_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        min_atr_ratio: float = 1.0,
        scale: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if atr_days < 2:
            raise ValueError("atr_days must be >= 2")
        if min_atr_ratio <= 0 or scale <= 0:
            raise ValueError("min_atr_ratio and scale must be positive")
        self._atr_days = atr_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_atr_ratio = min_atr_ratio
        self._scale = scale

    @property
    def name(self) -> str:
        return "atr_ratio"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._atr_days + 2
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 4)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        trs = AtrBreakoutModel._true_ranges(bars[-(self._atr_days + 1) :])
        if len(trs) < self._atr_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_tr"},
            )
        atr = sum(trs[-self._atr_days :]) / self._atr_days
        last_tr = trs[-1]
        atr_ratio = (last_tr / atr) if atr > 1e-12 else 0.0
        if atr_ratio < self._min_atr_ratio:
            hard = 0.0
        else:
            hard = min(1.0, (atr_ratio - self._min_atr_ratio) / max(1e-9, self._scale))
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "atr": atr,
                "atr_ratio": atr_ratio,
                "hard": hard,
                "tilt": self._tilt,
                "min_atr_ratio": self._min_atr_ratio,
                "scale": self._scale,
            },
        )
