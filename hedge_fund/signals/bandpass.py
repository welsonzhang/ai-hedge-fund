"""Ehlers BandPass filter — OHLC-only (Futu-safe).

Isolates a cycle band around `period` with fractional bandwidth.
Long when bandpass/close is *above* a floor, distinct from roofing,
ssf, decycler, fisher, and cyber_cycle.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import cos, pi, sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _bandpass(closes: list[float], period: int, bandwidth: float) -> list[float]:
    if len(closes) < 3 or period < 4 or bandwidth <= 0:
        return []
    beta = cos(2.0 * pi / period)
    gamma = 1.0 / cos(2.0 * pi * bandwidth / period)
    disc = gamma * gamma - 1.0
    if disc < 0:
        return []
    alpha = gamma - sqrt(disc)
    bp = [0.0, 0.0]
    for i in range(2, len(closes)):
        val = (
            0.5 * (1.0 - alpha) * (closes[i] - closes[i - 2])
            + beta * (1.0 + alpha) * bp[i - 1]
            - alpha * bp[i - 2]
        )
        bp.append(val)
    return bp


class BandpassModel(QuantModel):
    """Long-only Ehlers BandPass strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        period: int = 20,
        bandwidth: float = 0.3,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_bp: float = 0.0,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if period < 4:
            raise ValueError("period must be >= 4")
        if bandwidth <= 0:
            raise ValueError("bandwidth must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._period = period
        self._bandwidth = bandwidth
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_bp = min_bp
        self._scale = scale

    @property
    def name(self) -> str:
        return "bandpass"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._period + 30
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
        bp = _bandpass(closes, self._period, self._bandwidth)
        c = closes[-1]
        if not bp or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bp_undefined"},
            )
        score = bp[-1] / c
        if score < self._min_bp:
            hard = 0.0
        else:
            hard = min(1.0, (score - self._min_bp) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "bp": bp[-1],
                "score": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_bp": self._min_bp,
                "scale": self._scale,
                "period": self._period,
                "bandwidth": self._bandwidth,
            },
        )
