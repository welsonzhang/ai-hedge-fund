"""Elder Thermometer cool-down — OHLC-only (Futu-safe).

Thermometer = |H−L| (or gap-adjusted range). Long when today's heat is
*below* an EMA of heat (cooling) *and* close is above prior close.
Distinct from atr_ratio, vol_contraction, nr7, and mass_index.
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


def _therm(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    period: int,
) -> float | None:
    if period < 2 or len(closes) < period + 2:
        return None
    heat = []
    for i in range(1, len(closes)):
        # Elder: max of |H-prevC|, |L-prevC|, |H-L|
        h = highs[i]
        l = lows[i]
        pc = closes[i - 1]
        heat.append(max(abs(h - pc), abs(l - pc), h - l))
    ema = _ema(heat, period)
    if len(ema) < 1 or ema[-1] <= 0:
        return None
    # Cool ratio: how far below the heat EMA (positive = cooler)
    return (ema[-1] - heat[-1]) / ema[-1]


class ElderThermModel(QuantModel):
    """Long-only Elder Thermometer cool-down strength."""

    investment_approach = "long_only"
    horizon_days = 22

    def __init__(
        self,
        *,
        lookback_days: int = 22,
        min_bars: int = 50,
        tilt: float = 0.5,
        min_cool: float = 0.0,
        scale: float = 0.5,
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
        self._min_cool = min_cool
        self._scale = scale

    @property
    def name(self) -> str:
        return "elder_therm"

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
        cool = _therm(highs, lows, closes, self._lookback_days)
        if cool is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "therm_undefined"},
            )
        up = closes[-1] > closes[-2]
        if not up or cool < self._min_cool:
            hard = 0.0
        else:
            hard = min(1.0, (cool - self._min_cool) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cool": cool,
                "up": up,
                "hard": hard,
                "tilt": self._tilt,
                "min_cool": self._min_cool,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
