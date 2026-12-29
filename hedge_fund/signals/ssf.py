"""Ehlers Super Smoother Filter distance — OHLC-only (Futu-safe).

2-pole Super Smoother (Ehlers) of close. Long when (close − SSF) / close is
*above* a floor, distinct from ema_spread, tema, dema, zlema, and hull.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import cos, exp, pi

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ssf(closes: list[float], period: int) -> float | None:
    if period < 2 or len(closes) < period + 2:
        return None
    a1 = exp(-1.414 * pi / period)
    b1 = 2.0 * a1 * cos(1.414 * pi / period)
    c2 = b1
    c3 = -a1 * a1
    c1 = 1.0 - c2 - c3
    out = [closes[0], closes[1]]
    for i in range(2, len(closes)):
        out.append(c1 * (closes[i] + closes[i - 1]) / 2.0 + c2 * out[i - 1] + c3 * out[i - 2])
    return out[-1]


class SsfModel(QuantModel):
    """Long-only Super Smoother distance strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 10,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.04,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "ssf"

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
        s = _ssf(closes, self._lookback_days)
        c = closes[-1]
        if s is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ssf_undefined"},
            )
        dist = (c - s) / c
        if dist < self._min_dist:
            hard = 0.0
        else:
            hard = min(1.0, (dist - self._min_dist) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "dist": dist,
                "ssf": s,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
