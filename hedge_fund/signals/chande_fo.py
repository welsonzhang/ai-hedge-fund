"""Chande Forecast Oscillator — OHLC only (Futu-safe).

Fit close ~ a + b·t over lookback; forecast = a + b·(n−1) at the last bar.
CFO = 100 · (close − forecast) / close. Long when CFO is *below* a ceiling
(price under the regression line — mean-reversion to trend), distinct from
linreg (slope thrust) and ret_z (return z-score).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class ChandeFoModel(QuantModel):
    """Long-only Chande Forecast Oscillator oversold strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        max_cfo: float = 0.0,
        scale: float = 2.0,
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
        self._max_cfo = max_cfo
        self._scale = scale

    @property
    def name(self) -> str:
        return "chande_fo"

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
        b = cov / var_x
        a = y_bar - b * x_bar
        forecast = a + b * (n - 1)
        close = closes[-1]
        cfo = 100.0 * (close - forecast) / close
        if cfo > self._max_cfo:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_cfo - cfo) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cfo": cfo,
                "forecast": forecast,
                "hard": hard,
                "tilt": self._tilt,
                "max_cfo": self._max_cfo,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
