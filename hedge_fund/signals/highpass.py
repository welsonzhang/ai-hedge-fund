"""Ehlers high-pass filter — OHLC-only (Futu-safe).

Standalone 2-pole high-pass (no SSF stage). Long when hp/close is *above*
a floor, distinct from roofing, bandpass, decycler, and cyber_cycle.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import cos, pi, sin

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _highpass(closes: list[float], period: int) -> list[float]:
    if len(closes) < 3 or period < 4:
        return []
    omega = 2.0 * pi / period
    c = cos(omega)
    if abs(c) < 1e-9:
        return []
    alpha = (c + sin(omega) - 1.0) / c
    hp = [0.0, 0.0]
    for i in range(2, len(closes)):
        val = (
            (1.0 - alpha / 2.0) ** 2 * (closes[i] - 2.0 * closes[i - 1] + closes[i - 2])
            + 2.0 * (1.0 - alpha) * hp[i - 1]
            - (1.0 - alpha) ** 2 * hp[i - 2]
        )
        hp.append(val)
    return hp


class HighpassModel(QuantModel):
    """Long-only Ehlers high-pass strength."""

    investment_approach = "long_only"
    horizon_days = 48

    def __init__(
        self,
        *,
        period: int = 48,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_hp: float = 0.0,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if period < 4:
            raise ValueError("period must be >= 4")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._period = period
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_hp = min_hp
        self._scale = scale

    @property
    def name(self) -> str:
        return "highpass"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._period + 20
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
        hp = _highpass(closes, self._period)
        c = closes[-1]
        if not hp or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "hp_undefined"},
            )
        score = hp[-1] / c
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
                "hp": hp[-1],
                "score": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_hp": self._min_hp,
                "scale": self._scale,
                "period": self._period,
            },
        )
