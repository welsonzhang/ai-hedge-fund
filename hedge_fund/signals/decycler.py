"""Ehlers High-Pass Decycler distance — OHLC-only (Futu-safe).

Simple 1-pole high-pass: HP = (1−α)/2 · (close − close_prev) + (1−α)·HP_prev
with α = (cos(ω)+sin(ω)−1)/cos(ω), ω=2π/period. Long when HP/close is *above*
a floor, distinct from cyber_cycle, dpo, and residual momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import cos, pi, sin

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _decycler_hp(closes: list[float], period: int) -> float | None:
    if period < 2 or len(closes) < period + 2:
        return None
    omega = 2.0 * pi / period
    c = cos(omega)
    # guard near c≈1
    if abs(c) < 1e-9:
        return None
    alpha = (c + sin(omega) - 1.0) / c
    hp = 0.0
    for i in range(1, len(closes)):
        hp = (1.0 - alpha) / 2.0 * (closes[i] - closes[i - 1]) + (1.0 - alpha) * hp
    return hp


class DecyclerModel(QuantModel):
    """Long-only Ehlers decycler high-pass strength."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_hp: float = 0.0,
        scale: float = 0.02,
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
        self._min_hp = min_hp
        self._scale = scale

    @property
    def name(self) -> str:
        return "decycler"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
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
        hp = _decycler_hp(closes, self._lookback_days)
        c = closes[-1]
        if hp is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "hp_undefined"},
            )
        score = hp / c
        if score < self._min_hp:
            hard = 0.0
        else:
            hard = min(1.0, (score - self._min_hp) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "hp": hp,
                "score": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_hp": self._min_hp,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
