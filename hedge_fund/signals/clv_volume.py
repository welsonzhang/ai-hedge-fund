"""CLV × volume — OHLC-only (Futu-safe).

Product of close-location-value and relative volume when both bullish.
Distinct from closing_strength, volume_thrust, vp_confirm, net_pressure,
and clv_trend.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class ClvVolumeModel(QuantModel):
    """Long when CLV and relative volume both confirm."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        vol_lookback: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_clv: float = 0.1,
        min_rel_vol: float = 1.05,
        scale: float = 0.6,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if vol_lookback < 5:
            raise ValueError("vol_lookback must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._vol_lookback = vol_lookback
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_clv = min_clv
        self._min_rel_vol = min_rel_vol
        self._scale = scale

    @property
    def name(self) -> str:
        return "clv_volume"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._vol_lookback + 10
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
        clv = 0.0 if rng <= 1e-12 else (2.0 * (cl - lo) / rng) - 1.0
        vols = [float(b.volume) for b in bars[-(self._vol_lookback + 1) :]]
        if len(vols) < self._vol_lookback + 1 or vols[-1] <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_volume"},
            )
        avg = sum(vols[:-1]) / len(vols[:-1])
        if avg <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_avg_vol"},
            )
        rel = vols[-1] / avg
        score = max(0.0, clv) * max(0.0, rel - 1.0)
        if clv < self._min_clv or rel < self._min_rel_vol:
            hard = 0.0
        else:
            hard = min(1.0, score / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "clv": clv,
                "rel_vol": rel,
                "score": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_clv": self._min_clv,
                "min_rel_vol": self._min_rel_vol,
                "scale": self._scale,
                "vol_lookback": self._vol_lookback,
            },
        )
