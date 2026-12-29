"""Stiffness — fraction of closes above a slow MA (Futu-safe).

Counts how often price stays above an SMA over `lookback_days`. Long when
that fraction is *above* a floor, distinct from up_streak, efficiency_ratio,
and sma_distance.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _stiffness(closes: list[float], ma_period: int, lookback: int) -> float | None:
    need = ma_period + lookback
    if ma_period < 2 or lookback < 2 or len(closes) < need:
        return None
    above = 0
    for i in range(len(closes) - lookback, len(closes)):
        window = closes[i - ma_period + 1 : i + 1]
        sma = sum(window) / ma_period
        if closes[i] > sma:
            above += 1
    return above / lookback


class StiffnessModel(QuantModel):
    """Long-only stiffness strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        ma_period: int = 100,
        lookback_days: int = 60,
        min_bars: int = 120,
        tilt: float = 0.5,
        min_stiff: float = 0.5,
        scale: float = 0.3,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if ma_period < 2 or lookback_days < 2:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._ma_period = ma_period
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_stiff = min_stiff
        self._scale = scale

    @property
    def name(self) -> str:
        return "stiffness"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._ma_period + self._lookback_days + 5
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
        stiff = _stiffness(closes, self._ma_period, self._lookback_days)
        if stiff is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "stiff_undefined"},
            )
        if stiff < self._min_stiff:
            hard = 0.0
        else:
            hard = min(1.0, (stiff - self._min_stiff) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "stiff": stiff,
                "hard": hard,
                "tilt": self._tilt,
                "min_stiff": self._min_stiff,
                "scale": self._scale,
                "ma_period": self._ma_period,
                "lookback_days": self._lookback_days,
            },
        )
