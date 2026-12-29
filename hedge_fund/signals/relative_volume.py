"""Relative volume thrust — prices + volume (Futu-safe).

Long-only conviction when the latest session's volume exceeds a multiple of
the lookback average *and* the close is above the lookback open (up-day
thrust). Distinct from residual momentum: no benchmark residual.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel

_RV_TILT = 0.5


class RelativeVolumeModel(QuantModel):
    """Long-only relative-volume thrust on up days."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 15,
        tilt: float = _RV_TILT,
        min_rel_volume: float = 1.5,
        require_up: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if min_rel_volume <= 0:
            raise ValueError("min_rel_volume must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_rel_volume = min_rel_volume
        self._require_up = require_up

    @property
    def name(self) -> str:
        return "relative_volume"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        start = (
            date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 3)
        ).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, self._lookback_days):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        window = bars[-self._lookback_days :]
        vols = [int(getattr(b, "volume", 0) or 0) for b in window]
        closes = [b.close for b in window]
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        avg_vol = sum(vols) / len(vols)
        last_vol = float(vols[-1])
        rel = (last_vol / avg_vol) if avg_vol > 0 else 0.0
        up_ok = (not self._require_up) or (closes[-1] > closes[0])
        # Map rel volume above the floor into [0, 1] with soft saturation at 3×.
        if rel < self._min_rel_volume or not up_ok:
            hard = 0.0
        else:
            span = max(1e-9, 3.0 - self._min_rel_volume)
            hard = min(1.0, (rel - self._min_rel_volume) / span)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "rel_volume": rel,
                "min_rel_volume": self._min_rel_volume,
                "avg_volume": avg_vol,
                "last_volume": last_vol,
                "hard": hard,
                "tilt": self._tilt,
                "require_up": self._require_up,
                "up_ok": up_ok,
                "bars": len(window),
            },
        )
