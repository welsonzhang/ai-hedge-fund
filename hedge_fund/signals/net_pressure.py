"""Net buying pressure — OHLC-only (Futu-safe).

pressure = mean( CLV * volume ) / mean(volume), CLV = (2c-h-l)/(h-l).
Long when pressure exceeds a floor. Distinct from cmf, close_location,
volume_flow, and twiggs_mf.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _net_pressure(highs: list[float], lows: list[float], closes: list[float], vols: list[float]) -> float | None:
    n = min(len(highs), len(lows), len(closes), len(vols))
    if n < 10:
        return None
    num = 0.0
    den = 0.0
    for i in range(n):
        h, l, c, v = highs[i], lows[i], closes[i], max(vols[i], 0.0)
        rng = h - l
        clv = 0.0 if rng <= 1e-12 else (2.0 * c - h - l) / rng
        num += clv * v
        den += v
    if den <= 1e-12:
        return None
    return num / den


class NetPressureModel(QuantModel):
    """Long-only high volume-weighted CLV (net buying pressure)."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_pressure: float = 0.05,
        scale: float = 0.25,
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
        self._min_pressure = min_pressure
        self._scale = scale

    @property
    def name(self) -> str:
        return "net_pressure"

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
        window = bars[-self._lookback_days :]
        highs = [float(b.high) for b in window]
        lows = [float(b.low) for b in window]
        closes = [float(b.close) for b in window]
        vols = [float(b.volume) for b in window]
        p = _net_pressure(highs, lows, closes, vols)
        if p is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "pressure_undefined"},
            )
        if p <= self._min_pressure:
            hard = 0.0
        else:
            hard = min(1.0, (p - self._min_pressure) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "net_pressure": p,
                "hard": hard,
                "tilt": self._tilt,
                "min_pressure": self._min_pressure,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
