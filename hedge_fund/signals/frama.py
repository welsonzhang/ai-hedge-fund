"""Fractal Adaptive Moving Average distance — OHLC-only (Futu-safe).

FRAMA adapts EMA alpha via fractal dimension of the high–low path
(Ehlers). Long when (close − FRAMA) / close is *above* a floor, distinct
from kama, vidya, mcginley, and tema.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import exp, log

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _frama(highs: list[float], lows: list[float], closes: list[float], period: int) -> float | None:
    if period < 4 or period % 2 != 0 or len(closes) < period + 2:
        return None
    half = period // 2
    frama = closes[period - 1]
    for i in range(period, len(closes)):
        window_h = highs[i - period + 1 : i + 1]
        window_l = lows[i - period + 1 : i + 1]
        n1 = (max(window_h[:half]) - min(window_l[:half])) / half
        n2 = (max(window_h[half:]) - min(window_l[half:])) / half
        n3 = (max(window_h) - min(window_l)) / period
        if n1 > 0 and n2 > 0 and n3 > 0:
            dim = (log(n1 + n2) - log(n3)) / log(2.0)
        else:
            dim = 1.5
        # Ehlers: alpha = exp(-4.6 * (dim - 1))
        alpha = min(1.0, max(0.01, exp(-4.6 * (dim - 1.0))))
        frama = alpha * closes[i] + (1.0 - alpha) * frama
    return frama


class FramaModel(QuantModel):
    """Long-only FRAMA distance strength."""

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
        if lookback_days < 4 or lookback_days % 2 != 0:
            raise ValueError("lookback_days must be even and >= 4")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "frama"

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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        closes = [float(b.close) for b in bars]
        f = _frama(highs, lows, closes, self._lookback_days)
        c = closes[-1]
        if f is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "frama_undefined"},
            )
        dist = (c - f) / c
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
                "frama": f,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
