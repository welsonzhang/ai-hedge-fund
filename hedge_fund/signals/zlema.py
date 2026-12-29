"""Zero-Lag EMA distance — OHLC-only (Futu-safe).

ZLEMA = EMA(close + (close − close[lag]), span) with lag=(span−1)/2. Long when
(close − ZLEMA) / close is *above* a floor, distinct from ema_spread, vidya,
and sma_distance.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(vals: list[float], span: int) -> list[float]:
    if not vals:
        return []
    alpha = 2.0 / (span + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


def _zlema(closes: list[float], span: int) -> float | None:
    lag = max(1, (span - 1) // 2)
    if len(closes) < span + lag:
        return None
    de_lagged = []
    for i, c in enumerate(closes):
        if i < lag:
            de_lagged.append(c)
        else:
            de_lagged.append(c + (c - closes[i - lag]))
    series = _ema(de_lagged, span)
    return series[-1] if series else None


class ZlemaModel(QuantModel):
    """Long-only Zero-Lag EMA distance strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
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
        return "zlema"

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
        z = _zlema(closes, self._lookback_days)
        c = closes[-1]
        if z is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zlema_undefined"},
            )
        dist = (c - z) / c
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
                "zlema": z,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
