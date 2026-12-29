"""Volume-price confirmation — OHLC-only (Futu-safe).

Long when recent relative volume is elevated AND close-location-value
is bullish. Distinct from volume_thrust, net_pressure, closing_strength,
volume_flow, and relvol filters.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class VpConfirmModel(QuantModel):
    """Long-only when volume confirms bullish close location."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        vol_lookback: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_rel_vol: float = 1.1,
        min_clv: float = 0.15,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if vol_lookback < 5:
            raise ValueError("vol_lookback must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._vol_lookback = vol_lookback
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_rel_vol = min_rel_vol
        self._min_clv = min_clv
        self._scale = scale

    @property
    def name(self) -> str:
        return "vp_confirm"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._lookback_days, self._vol_lookback) + 10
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
        last = bars[-1]
        hi, lo, cl = float(last.high), float(last.low), float(last.close)
        rng = hi - lo
        clv = 0.0 if rng <= 1e-12 else (2.0 * (cl - lo) / rng) - 1.0  # [-1, 1]
        vols = [float(b.volume) for b in bars[-(self._vol_lookback + 1) :]]
        if len(vols) < self._vol_lookback + 1 or vols[-1] <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_volume"},
            )
        avg_vol = sum(vols[:-1]) / len(vols[:-1])
        if avg_vol <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_avg_vol"},
            )
        rel_vol = vols[-1] / avg_vol
        # Combine: both gates must clear; score is product of soft excesses
        if rel_vol < self._min_rel_vol or clv < self._min_clv:
            hard = 0.0
        else:
            rv_part = min(1.0, (rel_vol - self._min_rel_vol) / self._scale)
            clv_part = min(1.0, (clv - self._min_clv) / (1.0 - self._min_clv + 1e-9))
            hard = min(1.0, 0.5 * rv_part + 0.5 * clv_part)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "clv": clv,
                "rel_vol": rel_vol,
                "hard": hard,
                "tilt": self._tilt,
                "min_rel_vol": self._min_rel_vol,
                "min_clv": self._min_clv,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
