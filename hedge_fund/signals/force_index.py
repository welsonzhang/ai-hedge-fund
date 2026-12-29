"""Elder Force Index — OHLC+volume only (Futu-safe).

Force Index = close-to-close return × relative volume, EMA-smoothed.
Long when the smoothed FI is *below* a ceiling (selling-pressure exhaustion),
distinct from OBV (cumulative signed volume path) and MFI (RSI of money flow).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class ForceIndexModel(QuantModel):
    """Long-only negative Force Index (selling exhaustion) strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 13,
        min_bars: int = 20,
        tilt: float = 0.5,
        max_fi: float = 0.0,
        scale: float = 0.02,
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
        self._max_fi = max_fi
        self._scale = scale

    @property
    def name(self) -> str:
        return "force_index"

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
        closes = [float(b.close) for b in bars]
        vols = [float(getattr(b, "volume", 0) or 0) for b in bars]
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        # Dimensionless force: return × relative volume vs trailing avg.
        forces: list[float] = []
        for i in range(1, len(bars)):
            prev = closes[i - 1]
            ret = (closes[i] - prev) / prev
            trail = vols[max(0, i - self._lookback_days) : i]
            avg_vol = sum(trail) / len(trail) if trail else 0.0
            rel = (vols[i] / avg_vol) if avg_vol > 0 else 0.0
            forces.append(ret * rel)
        if len(forces) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_forces"},
            )
        # EMA of force over lookback (alpha = 2/(n+1)).
        alpha = 2.0 / (self._lookback_days + 1)
        efi = forces[0]
        for f in forces[1:]:
            efi = alpha * f + (1.0 - alpha) * efi
        if efi > self._max_fi:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_fi - efi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "efi": efi,
                "hard": hard,
                "tilt": self._tilt,
                "max_fi": self._max_fi,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
