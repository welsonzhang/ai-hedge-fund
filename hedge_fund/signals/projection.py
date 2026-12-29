"""Projection Oscillator — OHLC-only (Futu-safe).

Linear-regression projection of close over `lookback_days`, scored as
(close − proj) / ATR. Long when price is *above* its own projection.
Distinct from linreg (slope-only), bollinger_z, and sma_distance.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _atr_last(highs: list[float], lows: list[float], closes: list[float], period: int) -> float | None:
    if len(closes) < period + 1:
        return None
    trs = []
    for i in range(len(closes) - period, len(closes)):
        prev = closes[i - 1]
        tr = max(highs[i] - lows[i], abs(highs[i] - prev), abs(lows[i] - prev))
        trs.append(tr)
    return sum(trs) / period if trs else None


def _projection(closes: list[float], lookback: int) -> float | None:
    if lookback < 3 or len(closes) < lookback:
        return None
    window = closes[-lookback:]
    n = float(lookback)
    xs = list(range(lookback))
    mean_x = (n - 1) / 2.0
    mean_y = sum(window) / n
    var_x = sum((x - mean_x) ** 2 for x in xs)
    if var_x <= 0:
        return None
    cov = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, window))
    slope = cov / var_x
    intercept = mean_y - slope * mean_x
    # project one step ahead of last index
    return intercept + slope * lookback


class ProjectionModel(QuantModel):
    """Long-only projection oscillator strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_z: float = 0.0,
        scale: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 3:
            raise ValueError("lookback_days must be >= 3")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_z = min_z
        self._scale = scale

    @property
    def name(self) -> str:
        return "projection"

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
        proj = _projection(closes, self._lookback_days)
        atr = _atr_last(highs, lows, closes, min(14, self._lookback_days))
        if proj is None or atr is None or atr <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "proj_undefined"},
            )
        z = (closes[-1] - proj) / atr
        if z < self._min_z:
            hard = 0.0
        else:
            hard = min(1.0, (z - self._min_z) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "z": z,
                "proj": proj,
                "atr": atr,
                "hard": hard,
                "tilt": self._tilt,
                "min_z": self._min_z,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
