"""SuperTrend — OHLC only (Futu-safe).

Bands = HL2 ± atr_mult × ATR; direction flips when close crosses the active
band. Long when in an uptrend (direction = +1), with conviction from distance
above the lower band. Distinct from atr_breakout (near-high + ATR expansion)
and Keltner (EMA mid ± ATR without flip state).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class SupertrendModel(QuantModel):
    """Long-only SuperTrend uptrend strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 10,
        atr_mult: float = 3.0,
        min_bars: int = 30,
        tilt: float = 0.5,
        scale: float = 0.05,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if atr_mult <= 0:
            raise ValueError("atr_mult must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._atr_mult = atr_mult
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale

    @property
    def name(self) -> str:
        return "supertrend"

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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        if any(c <= 0 or h <= 0 or l <= 0 for c, h, l in zip(closes, highs, lows)):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        # Wilder ATR seed then rolling.
        trs: list[float] = [highs[0] - lows[0]]
        for i in range(1, len(closes)):
            trs.append(
                max(
                    highs[i] - lows[i],
                    abs(highs[i] - closes[i - 1]),
                    abs(lows[i] - closes[i - 1]),
                )
            )
        atr = sum(trs[: self._lookback_days]) / self._lookback_days
        direction = 1
        final_upper = 0.0
        final_lower = 0.0
        for i in range(self._lookback_days, len(closes)):
            if i > self._lookback_days:
                atr = atr + (trs[i] - atr) / self._lookback_days
            mid = (highs[i] + lows[i]) / 2.0
            basic_upper = mid + self._atr_mult * atr
            basic_lower = mid - self._atr_mult * atr
            if i == self._lookback_days:
                final_upper = basic_upper
                final_lower = basic_lower
                direction = 1 if closes[i] >= mid else -1
            else:
                final_upper = (
                    basic_upper
                    if basic_upper < final_upper or closes[i - 1] > final_upper
                    else final_upper
                )
                final_lower = (
                    basic_lower
                    if basic_lower > final_lower or closes[i - 1] < final_lower
                    else final_lower
                )
                if direction == 1 and closes[i] < final_lower:
                    direction = -1
                elif direction == -1 and closes[i] > final_upper:
                    direction = 1
        if direction < 0 or closes[-1] <= 0:
            hard = 0.0
        else:
            # Distance above lower band as fraction of price.
            excess = (closes[-1] - final_lower) / closes[-1]
            hard = min(1.0, max(0.0, excess / self._scale))
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "direction": direction,
                "lower": final_lower,
                "upper": final_upper,
                "hard": hard,
                "tilt": self._tilt,
                "atr_mult": self._atr_mult,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
