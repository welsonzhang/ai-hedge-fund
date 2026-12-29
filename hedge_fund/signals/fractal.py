"""Williams Fractal breakout — OHLC-only (Futu-safe).

Up-fractal: high[i-2] is max of highs[i-4..i]. Long when close is *above* the
most recent confirmed up-fractal by a floor fraction, distinct from pivot,
donchian, and alligator.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _last_up_fractal(highs: list[float]) -> float | None:
    # Need 5 bars ending at least 2 bars ago (confirm fractal).
    if len(highs) < 7:
        return None
    # scan confirmed centers from newest to oldest: center at i requires i+2 exists
    for i in range(len(highs) - 3, 1, -1):
        h = highs[i]
        if h >= highs[i - 2] and h >= highs[i - 1] and h >= highs[i + 1] and h >= highs[i + 2]:
            return h
    return None


class FractalModel(QuantModel):
    """Long-only Williams up-fractal breakout strength."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_break: float = 0.0,
        scale: float = 0.03,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_break = min_break
        self._scale = scale

    @property
    def name(self) -> str:
        return "fractal"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._min_bars + 10
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        closes = [float(b.close) for b in bars]
        level = _last_up_fractal(highs)
        c = closes[-1]
        if level is None or level < 1e-12 or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "no_fractal"},
            )
        brk = (c - level) / level
        if brk < self._min_break:
            hard = 0.0
        else:
            hard = min(1.0, (brk - self._min_break) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "break": brk,
                "fractal": level,
                "hard": hard,
                "tilt": self._tilt,
                "min_break": self._min_break,
                "scale": self._scale,
            },
        )
