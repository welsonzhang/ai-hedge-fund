"""Hull Moving Average distance — OHLC-only (Futu-safe).

HMA = WMA(2·WMA(n/2) − WMA(n), sqrt(n)). Long when (close − HMA) / close is
*above* a floor, distinct from ema_spread, zlema, vidya, and sma_distance.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _wma(vals: list[float], period: int) -> list[float]:
    if period < 1 or len(vals) < period:
        return []
    weights = list(range(1, period + 1))
    denom = period * (period + 1) / 2.0
    out: list[float] = []
    for i in range(period - 1, len(vals)):
        window = vals[i - period + 1 : i + 1]
        out.append(sum(w * v for w, v in zip(weights, window)) / denom)
    return out


def _hma(closes: list[float], period: int) -> float | None:
    half = max(1, period // 2)
    sqrt_n = max(1, int(round(sqrt(period))))
    wma_half = _wma(closes, half)
    wma_full = _wma(closes, period)
    if not wma_half or not wma_full:
        return None
    # Align to full WMA length (shorter half-series already starts earlier).
    offset = len(wma_half) - len(wma_full)
    if offset < 0:
        return None
    raw = [2.0 * wma_half[i + offset] - wma_full[i] for i in range(len(wma_full))]
    hma = _wma(raw, sqrt_n)
    return hma[-1] if hma else None


class HullModel(QuantModel):
    """Long-only Hull MA distance strength."""

    investment_approach = "long_only"
    horizon_days = 16

    def __init__(
        self,
        *,
        lookback_days: int = 16,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.04,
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
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "hull"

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
        h = _hma(closes, self._lookback_days)
        c = closes[-1]
        if h is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "hma_undefined"},
            )
        dist = (c - h) / c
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
                "hma": h,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
