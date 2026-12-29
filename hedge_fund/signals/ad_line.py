"""Accumulation/Distribution line slope — OHLC+volume (Futu-safe).

A/D accumulates CLV×volume. Long when recent A/D slope / price is *above* a
floor, distinct from cmf, obv, ii, and chaikin_osc.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class AdLineModel(QuantModel):
    """Long-only A/D line slope strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_slope: float = 0.0,
        scale: float = 0.02,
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
        return "ad_line"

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
        ad = 0.0
        series = []
        for b in bars:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            vol = float(getattr(b, "volume", 0.0) or 0.0)
            rng = h - l
            clv = 0.0 if rng < 1e-12 else ((c - l) - (h - c)) / rng
            ad += clv * vol
            series.append(ad)
        c = float(bars[-1].close)
        if c < 1e-12 or len(series) < self._lookback_days + 1:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ad_undefined"},
            )
        # normalize slope by price×median volume scale approx via lookback delta / (price * lookback)
        delta = series[-1] - series[-1 - self._lookback_days]
        # use average volume over lookback as scale
        vols = [float(getattr(b, "volume", 0.0) or 0.0) for b in bars[-self._lookback_days :]]
        avg_vol = sum(vols) / max(1, len(vols))
        denom = max(avg_vol * self._lookback_days, 1e-9)
        slope = delta / denom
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
                "delta": delta,
                "hard": hard,
                "tilt": self._tilt,
                "min_slope": self._min_slope,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
