"""Volume Price Trend — OHLC+volume (Futu-safe).

VPT accumulates volume · %Δclose. Long when recent VPT change / price is
*above* a floor (volume-confirmed advance), distinct from OBV (sign-only),
II (vol×CLV), and force_index (vol·ΔP raw).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class VptModel(QuantModel):
    """Long-only Volume Price Trend strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_delta: float = 0.0,
        scale: float = 5.0,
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
        self._min_delta = min_delta
        self._scale = scale

    @property
    def name(self) -> str:
        return "vpt"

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
        vpt = 0.0
        series = [0.0]
        for i in range(1, len(bars)):
            prev = float(bars[i - 1].close)
            c = float(bars[i].close)
            v = float(getattr(bars[i], "volume", 0) or 0)
            if prev > 1e-12 and v > 0:
                vpt += v * (c - prev) / prev
            series.append(vpt)
        # Scale by recent average volume so units are ~ % moves summed
        vols = [float(getattr(b, "volume", 0) or 0) for b in bars[-self._lookback_days :]]
        avg_v = sum(vols) / len(vols) if vols else 0.0
        if avg_v < 1e-12 or len(series) <= self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "vpt_undefined"},
            )
        delta = (series[-1] - series[-(self._lookback_days + 1)]) / avg_v
        if delta < self._min_delta:
            hard = 0.0
        else:
            hard = min(1.0, (delta - self._min_delta) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "delta": delta,
                "hard": hard,
                "tilt": self._tilt,
                "min_delta": self._min_delta,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
