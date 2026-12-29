"""Williams %R oversold — OHLC only (Futu-safe).

%R = (highest_high − close) / (highest_high − lowest_low) * -100.
Long when %R is *below* a floor (e.g. -80, oversold). Distinct from
stochastic (%K is inverted scale of the same range info) by using the
classic Williams threshold convention as a separate research arm.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class WilliamsRModel(QuantModel):
    """Long-only Williams %R oversold strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        max_r: float = -80.0,
        scale: float = 20.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if not -100.0 < max_r < 0.0:
            raise ValueError("max_r must be in (-100, 0)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_r = max_r
        self._scale = scale

    @property
    def name(self) -> str:
        return "williams_r"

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
        close = float(window[-1].close)
        if any(h <= 0 for h in highs) or any(l <= 0 for l in lows) or close <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        hh, ll = max(highs), min(lows)
        span = hh - ll
        wr = -50.0 if span <= 1e-12 else (hh - close) / span * -100.0
        if wr > self._max_r:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_r - wr) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "williams_r": wr,
                "hard": hard,
                "tilt": self._tilt,
                "max_r": self._max_r,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
