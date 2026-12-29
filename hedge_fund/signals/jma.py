"""Jurik Moving Average distance (approx) — OHLC-only (Futu-safe).

Phase-ratio recursive smoother approximating JMA. Long when
(close − JMA) / close is *above* a floor, distinct from tema, hull,
alma, mcginley, frama, and kama.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _jma(closes: list[float], length: int, phase: float) -> float | None:
    """Jurik-like 2-stage adaptive EMA (public approximation)."""
    if length < 2 or len(closes) < length + 5:
        return None
    phase_ratio = max(0.5, min(2.5, phase / 100.0 + 1.5))
    beta = 0.45 * (length - 1) / (0.45 * (length - 1) + 2.0)
    alpha = beta ** phase_ratio
    e0 = closes[0]
    e1 = 0.0
    e2 = 0.0
    jma = closes[0]
    for price in closes[1:]:
        e0 = (1.0 - alpha) * price + alpha * e0
        e1 = (price - e0) * (1.0 - beta) + beta * e1
        e2 = (e0 + phase_ratio * e1 - jma) * (1.0 - alpha) ** 2 + (alpha ** 2) * e2
        jma = e2 + jma
    return jma


class JmaModel(QuantModel):
    """Long-only JMA distance strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        phase: float = 50.0,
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
        self._phase = phase
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "jma"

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
        j = _jma(closes, self._lookback_days, self._phase)
        c = closes[-1]
        if j is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "jma_undefined"},
            )
        dist = (c - j) / c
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
                "jma": j,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "phase": self._phase,
            },
        )
