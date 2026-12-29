"""Arnaud Legoux Moving Average distance — OHLC-only (Futu-safe).

ALMA applies a Gaussian window with offset so the mean hugs recent price
more than a centered SMA. Long when (close − ALMA) / close is *above* a
floor, distinct from tema, hull, kama, frama, and mcginley.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import exp

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _alma(closes: list[float], period: int, offset: float, sigma: float) -> float | None:
    if period < 2 or len(closes) < period or sigma <= 0:
        return None
    m = offset * (period - 1)
    s = period / sigma
    weights = [exp(-((i - m) ** 2) / (2.0 * s * s)) for i in range(period)]
    wsum = sum(weights)
    if wsum < 1e-12:
        return None
    window = closes[-period:]
    return sum(w * p for w, p in zip(weights, window)) / wsum


class AlmaModel(QuantModel):
    """Long-only ALMA distance strength."""

    investment_approach = "long_only"
    horizon_days = 9

    def __init__(
        self,
        *,
        lookback_days: int = 9,
        offset: float = 0.85,
        sigma: float = 6.0,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.04,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if not 0.0 <= offset <= 1.0:
            raise ValueError("offset must be in [0, 1]")
        if sigma <= 0:
            raise ValueError("sigma must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._offset = offset
        self._sigma = sigma
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "alma"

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
        a = _alma(closes, self._lookback_days, self._offset, self._sigma)
        c = closes[-1]
        if a is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "alma_undefined"},
            )
        dist = (c - a) / c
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
                "alma": a,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "offset": self._offset,
                "sigma": self._sigma,
            },
        )
