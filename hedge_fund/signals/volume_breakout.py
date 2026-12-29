"""Volume breakout — OHLC+volume (Futu-safe).

Long when today's volume / ADV exceeds a floor *and* close is in the upper
portion of the day's range (close location). Distinct from relative_volume,
gap_thrust, volume_flow, and close_location.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class VolumeBreakoutModel(QuantModel):
    """Long-only volume surge + upper-range close."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        adv_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_rel_vol: float = 1.5,
        min_clv: float = 0.6,
        scale: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if adv_days < 5:
            raise ValueError("adv_days must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._adv_days = adv_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_rel_vol = min_rel_vol
        self._min_clv = min_clv
        self._scale = scale

    @property
    def name(self) -> str:
        return "volume_breakout"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._adv_days + 5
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
        vols = [max(0.0, float(b.volume)) for b in bars]
        last = bars[-1]
        hi, lo, cl = float(last.high), float(last.low), float(last.close)
        rng = hi - lo
        clv = 0.5 if rng <= 1e-12 else (cl - lo) / rng
        adv = sum(vols[-(self._adv_days + 1) : -1]) / self._adv_days
        if adv <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "adv_undefined"},
            )
        rel = vols[-1] / adv
        if rel <= self._min_rel_vol or clv <= self._min_clv:
            hard = 0.0
        else:
            hard = min(1.0, (rel - self._min_rel_vol) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "rel_vol": rel,
                "clv": clv,
                "hard": hard,
                "tilt": self._tilt,
                "min_rel_vol": self._min_rel_vol,
                "min_clv": self._min_clv,
                "scale": self._scale,
                "adv_days": self._adv_days,
            },
        )
