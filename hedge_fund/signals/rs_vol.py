"""Relative-strength × volume — OHLC-only (Futu-safe).

Stock excess return vs SPY over lookback, gated on elevated relative volume.
Distinct from residual_momentum, volume_resid, relative_volume, and rs_spy.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class RsVolModel(QuantModel):
    """Long when excess return vs SPY is strong with high relative volume."""

    investment_approach = "long_only"
    horizon_days = 21

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 21,
        vol_lookback: int = 20,
        min_bars: int = 50,
        tilt: float = 0.5,
        min_excess: float = 0.03,
        min_rel_vol: float = 1.1,
        scale: float = 0.12,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 10:
            raise ValueError("lookback_days must be >= 10")
        if vol_lookback < 5:
            raise ValueError("vol_lookback must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._vol_lookback = vol_lookback
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_excess = min_excess
        self._min_rel_vol = min_rel_vol
        self._scale = scale

    @property
    def name(self) -> str:
        return "rs_vol"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._lookback_days, self._vol_lookback) + 25
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        bench = [b for b in data_client.get_prices(self._benchmark, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need) or len(bench) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        s0 = float(bars[-(self._lookback_days + 1)].close)
        s1 = float(bars[-1].close)
        b0 = float(bench[-(self._lookback_days + 1)].close)
        b1 = float(bench[-1].close)
        if s0 <= 0 or b0 <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        excess = (s1 / s0 - 1.0) - (b1 / b0 - 1.0)
        vols = [float(x.volume) for x in bars[-(self._vol_lookback + 1) :]]
        if len(vols) < self._vol_lookback or sum(vols[:-1]) <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_volume"},
            )
        avg = sum(vols[:-1]) / (len(vols) - 1)
        rel_vol = vols[-1] / avg if avg > 0 else 0.0
        if excess <= self._min_excess or rel_vol < self._min_rel_vol:
            hard = 0.0
        else:
            hard = min(1.0, (excess - self._min_excess) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "excess": excess,
                "rel_vol": rel_vol,
                "hard": hard,
                "tilt": self._tilt,
                "min_excess": self._min_excess,
                "min_rel_vol": self._min_rel_vol,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
