"""Volume rate-of-change with price confirm — OHLC+volume (Futu-safe).

Long when volume ROC is *above* a floor and close return over the same window
is positive, distinct from relative_volume, vol_osc, and volume_trend.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class VolRocModel(QuantModel):
    """Long-only volume ROC + positive price strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 10,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_vroc: float = 0.0,
        scale: float = 1.0,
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
        self._min_vroc = min_vroc
        self._scale = scale

    @property
    def name(self) -> str:
        return "vol_roc"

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
        vols = [float(getattr(b, "volume", 0.0) or 0.0) for b in bars]
        closes = [float(b.close) for b in bars]
        v0 = vols[-1 - self._lookback_days]
        v1 = vols[-1]
        c0 = closes[-1 - self._lookback_days]
        c1 = closes[-1]
        if v0 < 1e-9 or c0 < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_base"},
            )
        vroc = v1 / v0 - 1.0
        pret = c1 / c0 - 1.0
        if pret <= 0 or vroc < self._min_vroc:
            hard = 0.0
        else:
            hard = min(1.0, (vroc - self._min_vroc) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vroc": vroc,
                "pret": pret,
                "hard": hard,
                "tilt": self._tilt,
                "min_vroc": self._min_vroc,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
