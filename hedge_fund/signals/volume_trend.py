"""Volume trend — OHLC+volume only (Futu-safe).

Long when recent average volume exceeds a longer baseline (volume accelerating).
Distinct from relative_volume (single-bar vs N-day avg) and from price-path
momentum clones.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class VolumeTrendModel(QuantModel):
    """Long-only volume acceleration strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        short_days: int = 5,
        long_days: int = 20,
        min_bars: int = 25,
        tilt: float = 0.5,
        scale: float = 0.5,
        min_ratio: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if short_days < 1 or long_days <= short_days:
            raise ValueError("need 1 <= short_days < long_days")
        if scale <= 0 or min_ratio <= 0:
            raise ValueError("scale and min_ratio must be positive")
        self._short_days = short_days
        self._long_days = long_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._min_ratio = min_ratio

    @property
    def name(self) -> str:
        return "volume_trend"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._long_days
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
        vols = [float(getattr(b, "volume", 0) or 0) for b in bars[-need:]]
        if any(v < 0 for v in vols) or sum(vols) <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_volume"},
            )
        short_avg = sum(vols[-self._short_days :]) / self._short_days
        long_avg = sum(vols) / self._long_days
        ratio = (short_avg / long_avg) if long_avg > 1e-12 else 1.0
        if ratio < self._min_ratio:
            hard = 0.0
        else:
            hard = min(1.0, (ratio - self._min_ratio) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vol_ratio": ratio,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
                "min_ratio": self._min_ratio,
                "short_days": self._short_days,
                "long_days": self._long_days,
            },
        )
