"""Rolling VWAP distance — OHLC+volume (Futu-safe).

VWAP = Σ(typical·vol) / Σ(vol) over lookback; typical = (H+L+C)/3.
Long when (close − VWAP)/VWAP is *below* a ceiling (price cheap vs volume-
weighted fair value), distinct from typical_momentum (typical return) and
amihud (impact).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class VwapDistModel(QuantModel):
    """Long-only below-VWAP strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 25,
        tilt: float = 0.5,
        max_dist: float = 0.0,
        scale: float = 0.03,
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
        self._max_dist = max_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "vwap_dist"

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
            if h <= 0 or l <= 0 or c <= 0 or v <= 0:
                continue
            typical = (h + l + c) / 3.0
            num += typical * v
            den += v
        if den <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "no_volume"},
            )
        vwap = num / den
        close = float(window[-1].close)
        dist = (close - vwap) / vwap
        if dist > self._max_dist:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_dist - dist) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vwap": vwap,
                "dist": dist,
                "hard": hard,
                "tilt": self._tilt,
                "max_dist": self._max_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
