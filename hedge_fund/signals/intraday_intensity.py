"""Intraday Intensity — OHLC+volume (Futu-safe).

II = Σ[((2C−H−L)/(H−L)) · V] / Σ(V) over lookback. Long when II is *above*
a floor (closes near highs on volume), distinct from CLV (unweighted bar
location), CMF (money flow multiplier), and BOP ((C−O)/(H−L)).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class IntradayIntensityModel(QuantModel):
    """Long-only Intraday Intensity strength."""

    investment_approach = "long_only"
    horizon_days = 21

    def __init__(
        self,
        *,
        lookback_days: int = 21,
        min_bars: int = 25,
        tilt: float = 0.5,
        min_ii: float = 0.0,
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
        self._min_ii = min_ii
        self._scale = scale

    @property
    def name(self) -> str:
        return "intraday_intensity"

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
        window = bars[-self._lookback_days :]
        num = 0.0
        den = 0.0
        for b in window:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            v = float(getattr(b, "volume", 0) or 0)
            span = h - l
            if span <= 1e-12 or v <= 0:
                continue
            num += ((2.0 * c - h - l) / span) * v
            den += v
        if den <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "no_volume"},
            )
        ii = num / den
        if ii < self._min_ii:
            hard = 0.0
        else:
            hard = min(1.0, (ii - self._min_ii) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ii": ii,
                "hard": hard,
                "tilt": self._tilt,
                "min_ii": self._min_ii,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
