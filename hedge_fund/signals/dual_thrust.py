"""Dual Thrust range breakout strength — OHLC-only (Futu-safe).

Range = max(HH-LC, HC-LL) over lookback; buy line = open + k1*range.
Long when (close − buy_line) / close is *above* a floor, distinct from
donchian, atr_breakout, and bollinger_z.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _dual_thrust(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    lookback: int,
    k1: float,
) -> float | None:
    if lookback < 2 or len(closes) < lookback + 1 or k1 <= 0:
        return None
    # Exclude today from range window (prior lookback bars)
    window_h = highs[-(lookback + 1) : -1]
    window_l = lows[-(lookback + 1) : -1]
    window_c = closes[-(lookback + 1) : -1]
    if len(window_h) < lookback:
        return None
    hh = max(window_h)
    ll = min(window_l)
    hc = max(window_c)
    lc = min(window_c)
    rng = max(hh - lc, hc - ll)
    if rng < 1e-12:
        return None
    # Use prior close as proxy for next open (daily PIT)
    buy = closes[-2] + k1 * rng
    c = closes[-1]
    if c < 1e-12:
        return None
    return (c - buy) / c


class DualThrustModel(QuantModel):
    """Long-only Dual Thrust breakout strength."""

    investment_approach = "long_only"
    horizon_days = 4

    def __init__(
        self,
        *,
        lookback_days: int = 4,
        k1: float = 0.5,
        min_bars: int = 20,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2 or k1 <= 0:
            raise ValueError("invalid params")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._k1 = k1
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "dual_thrust"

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
        dist = _dual_thrust(highs, lows, closes, self._lookback_days, self._k1)
        if dist is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "dt_undefined"},
            )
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
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "k1": self._k1,
            },
        )
