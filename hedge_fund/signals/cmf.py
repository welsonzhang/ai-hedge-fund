"""Chaikin Money Flow — OHLC+volume only (Futu-safe).

CMF = sum(CLV * volume) / sum(volume) over N days. Long when CMF is positive
(accumulation). Distinct from close_location (single-bar CLV), body_ratio, and
volume_trend.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class CmfModel(QuantModel):
    """Long-only Chaikin Money Flow strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 25,
        tilt: float = 0.5,
        scale: float = 0.20,
        min_cmf: float = 0.0,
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
        self._scale = scale
        self._min_cmf = min_cmf

    @property
    def name(self) -> str:
        return "cmf"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days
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
        mfv_sum = 0.0
        vol_sum = 0.0
        for b in bars[-need:]:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            v = float(getattr(b, "volume", 0) or 0)
            if h <= 0 or l <= 0 or c <= 0 or v < 0 or h < l:
                continue
            span = h - l
            clv = 0.0 if span <= 1e-12 else ((c - l) - (h - c)) / span
            mfv_sum += clv * v
            vol_sum += v
        if vol_sum <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_volume"},
            )
        cmf = mfv_sum / vol_sum
        if cmf < self._min_cmf:
            hard = 0.0
        else:
            hard = min(1.0, (cmf - self._min_cmf) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cmf": cmf,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
                "min_cmf": self._min_cmf,
                "lookback_days": self._lookback_days,
            },
        )
