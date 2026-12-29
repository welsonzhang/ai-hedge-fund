"""Twin Range Filter — OHLC-only (Futu-safe).

Smooths an EMA of mid-price with an ATR-scaled band; long when close is
*above* the upper filter. Distinct from keltner, supertrend, and atr_breakout
(no channel midline proximity — hard one-sided filter cross).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(vals: list[float], period: int) -> list[float]:
    if not vals or period < 1:
        return []
    alpha = 2.0 / (period + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


def _atr(highs: list[float], lows: list[float], closes: list[float], period: int) -> list[float]:
    if len(closes) < 2:
        return []
    trs = [highs[0] - lows[0]]
    for i in range(1, len(closes)):
        tr = max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1]))
        trs.append(tr)
    return _ema(trs, period)


def _twin_range(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    period: int,
    mult: float,
) -> float | None:
    if period < 2 or len(closes) < period + 5:
        return None
    mid = [(h + l) / 2.0 for h, l in zip(highs, lows)]
    smooth = _ema(mid, period)
    atr = _atr(highs, lows, closes, period)
    if len(smooth) < 2 or len(atr) < 2:
        return None
    upper = smooth[-1] + mult * atr[-1]
    last = closes[-1]
    if atr[-1] <= 0:
        return None
    # Signed distance above upper in ATR units
    return (last - upper) / atr[-1]


class TwinRangeModel(QuantModel):
    """Long-only Twin Range Filter strength."""

    investment_approach = "long_only"
    horizon_days = 27

    def __init__(
        self,
        *,
        lookback_days: int = 27,
        mult: float = 1.5,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_excess: float = 0.0,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2 or mult <= 0:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._mult = mult
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_excess = min_excess
        self._scale = scale

    @property
    def name(self) -> str:
        return "twin_range"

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
        excess = _twin_range(highs, lows, closes, self._lookback_days, self._mult)
        if excess is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "filter_undefined"},
            )
        if excess < self._min_excess:
            hard = 0.0
        else:
            hard = min(1.0, (excess - self._min_excess) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "excess": excess,
                "hard": hard,
                "tilt": self._tilt,
                "min_excess": self._min_excess,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "mult": self._mult,
            },
        )
