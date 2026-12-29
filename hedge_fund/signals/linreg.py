"""Linear-regression slope — OHLC only (Futu-safe).

Fit close ~ a + b·t over lookback; long when slope *b* is *above* a floor
(trend thrust via OLS), distinct from raw roc (endpoint return) and
return_accel (second difference).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class LinregModel(QuantModel):
    """Long-only linear-regression slope strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 25,
        tilt: float = 0.5,
        min_slope: float = 0.0,
        scale: float = 0.5,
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
        self._min_slope = min_slope
        self._scale = scale

    @property
    def name(self) -> str:
        return "linreg"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 5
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
        closes = [float(b.close) for b in bars[-self._lookback_days :]]
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        n = len(closes)
        xs = list(range(n))
        x_bar = (n - 1) / 2.0
        y_bar = sum(closes) / n
        var_x = sum((x - x_bar) ** 2 for x in xs)
        if var_x <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_x"},
            )
        cov = sum((x - x_bar) * (y - y_bar) for x, y in zip(xs, closes))
        # Normalize slope as fraction of price per day × lookback → dimensionless.
        slope = (cov / var_x) / y_bar * self._lookback_days
        if slope < self._min_slope:
            hard = 0.0
        else:
            hard = min(1.0, (slope - self._min_slope) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "slope": slope,
                "hard": hard,
                "tilt": self._tilt,
                "min_slope": self._min_slope,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
