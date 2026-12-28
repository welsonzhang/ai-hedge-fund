"""Close percentile — OHLC only (Futu-safe).

Conviction rises with where the latest close sits in the lookback min–max
range (0 at the low, 1 at the high). Distinct from Donchian (soft floor near
high only) and from bollinger_z (no std; level rank only).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class ClosePercentileModel(QuantModel):
    """Long-only close rank within lookback high–low range."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 55,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_percentile: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if not 0.0 <= min_percentile < 1.0:
            raise ValueError("min_percentile must be in [0, 1)")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_percentile = min_percentile

    @property
    def name(self) -> str:
        return "close_percentile"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days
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
        window = bars[-need:]
        highs = [float(getattr(b, "high", b.close) or b.close) for b in window]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in window]
        last = float(window[-1].close)
        if last <= 0 or any(h <= 0 or l <= 0 for h, l in zip(highs, lows)):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        hi, lo = max(highs), min(lows)
        span = hi - lo
        pct = 0.5 if span <= 1e-12 else (last - lo) / span
        if pct < self._min_percentile:
            hard = 0.0
        else:
            hard = min(1.0, (pct - self._min_percentile) / max(1e-9, 1.0 - self._min_percentile))
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "percentile": pct,
                "hard": hard,
                "tilt": self._tilt,
                "min_percentile": self._min_percentile,
                "high": hi,
                "low": lo,
            },
        )
