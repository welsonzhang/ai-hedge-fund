"""VIDYA distance — OHLC-only (Futu-safe).

VIDYA is a CMO-scaled EMA of closes. Long when (close − VIDYA) / close is
*above* a floor (price above adaptive mean), distinct from ema_spread,
sma_distance, and bollinger_z.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _cmo(closes: list[float], period: int) -> float:
    if len(closes) < period + 1:
        return 0.0
    up = down = 0.0
    for i in range(-period, 0):
        d = closes[i] - closes[i - 1]
        if d > 0:
            up += d
        else:
            down -= d
    denom = up + down
    if denom < 1e-12:
        return 0.0
    return (up - down) / denom


def _vidya(closes: list[float], period: int) -> float | None:
    if len(closes) < period + 5:
        return None
    # Seed with SMA
    v = sum(closes[:period]) / period
    for i in range(period, len(closes)):
        window = closes[: i + 1]
        cmo = abs(_cmo(window, period))
        alpha = cmo * 2.0 / (period + 1)
        v = alpha * closes[i] + (1.0 - alpha) * v
    return v


class VidyaModel(QuantModel):
    """Long-only VIDYA distance strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.05,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "vidya"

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
        v = _vidya(closes, self._lookback_days)
        c = closes[-1]
        if v is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "vidya_undefined"},
            )
        dist = (c - v) / c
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
                "vidya": v,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
