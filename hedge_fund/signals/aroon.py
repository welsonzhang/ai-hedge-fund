"""Aroon Up — OHLC only (Futu-safe).

Aroon Up = 100 × (lookback − bars_since_highest_high) / lookback.
Long when Aroon Up is *above* a floor (fresh highs / trend continuation),
distinct from ADX (DI magnitude) and Donchian (breakout level itself).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class AroonModel(QuantModel):
    """Long-only Aroon Up strength above a floor."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 25,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_aroon: float = 70.0,
        scale: float = 30.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if not 0.0 < min_aroon < 100.0:
            raise ValueError("min_aroon must be in (0, 100)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_aroon = min_aroon
        self._scale = scale

    @property
    def name(self) -> str:
        return "aroon"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 2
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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in window]
        if any(h <= 0 for h in highs):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        peak_i = max(range(len(highs)), key=lambda i: highs[i])
        bars_since = len(highs) - 1 - peak_i
        aroon_up = 100.0 * (self._lookback_days - bars_since) / self._lookback_days
        if aroon_up < self._min_aroon:
            hard = 0.0
        else:
            hard = min(1.0, (aroon_up - self._min_aroon) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "aroon_up": aroon_up,
                "hard": hard,
                "tilt": self._tilt,
                "min_aroon": self._min_aroon,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
