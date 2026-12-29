"""Volatility contraction (squeeze) — OHLC only (Futu-safe).

Long when the latest true range is *below* its ATR average (range compression).
Distinct from atr_ratio / atr_breakout (expansion) and from efficiency_ratio
(path net/path length).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.atr_breakout import AtrBreakoutModel
from hedge_fund.signals.base import QuantModel


class VolContractionModel(QuantModel):
    """Long-only ATR compression strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        atr_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        max_atr_ratio: float = 1.0,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if atr_days < 2:
            raise ValueError("atr_days must be >= 2")
        if max_atr_ratio <= 0 or scale <= 0:
            raise ValueError("max_atr_ratio and scale must be positive")
        self._atr_days = atr_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_atr_ratio = max_atr_ratio
        self._scale = scale

    @property
    def name(self) -> str:
        return "vol_contraction"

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
        atr_ratio = (last_tr / atr) if atr > 1e-12 else 1.0
        if atr_ratio > self._max_atr_ratio:
            hard = 0.0
        else:
            # More compressed → higher hard (distance below max_atr_ratio).
            hard = min(1.0, (self._max_atr_ratio - atr_ratio) / self._scale)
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
                "max_atr_ratio": self._max_atr_ratio,
                "scale": self._scale,
            },
        )
