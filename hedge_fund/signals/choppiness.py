"""Choppiness Index (trendiness) — OHLC-only (Futu-safe).

CI = 100 * log10(sum(TR)/ (HH-LL)) / log10(n). Low CI ⇒ trending.
Long when (100 − CI) / 100 is *above* a floor (and price above mid),
distinct from efficiency_ratio, adx, atr_ratio, and stiffness.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log10

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _choppiness(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    period: int,
) -> float | None:
    if period < 2 or len(closes) < period + 1:
        return None
    trs = []
    for i in range(len(closes) - period, len(closes)):
        prev = closes[i - 1]
        tr = max(highs[i] - lows[i], abs(highs[i] - prev), abs(lows[i] - prev))
        trs.append(tr)
    hh = max(highs[-period:])
    ll = min(lows[-period:])
    span = hh - ll
    if span < 1e-12:
        return None
    s = sum(trs)
    if s < 1e-12:
        return None
    return 100.0 * log10(s / span) / log10(period)


class ChoppinessModel(QuantModel):
    """Long-only inverse-choppiness (trendiness) strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_trend: float = 0.4,
        scale: float = 0.3,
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
        self._min_trend = min_trend
        self._scale = scale

    @property
    def name(self) -> str:
        return "choppiness"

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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        closes = [float(b.close) for b in bars]
        ci = _choppiness(highs, lows, closes, self._lookback_days)
        if ci is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ci_undefined"},
            )
        # Require price above mid of lookback for long-only direction
        mid = (max(highs[-self._lookback_days :]) + min(lows[-self._lookback_days :])) / 2.0
        if closes[-1] < mid:
            hard = 0.0
            trend = 0.0
        else:
            trend = max(0.0, min(1.0, (100.0 - ci) / 100.0))
            if trend < self._min_trend:
                hard = 0.0
            else:
                hard = min(1.0, (trend - self._min_trend) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ci": ci,
                "trend": trend if closes[-1] >= mid else 0.0,
                "hard": hard,
                "tilt": self._tilt,
                "min_trend": self._min_trend,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
