"""Commodity Channel Index oversold — OHLC only (Futu-safe).

CCI = (typical − SMA(typical)) / (0.015 × mean deviation). Long when CCI is
*below* a floor (oversold bounce). Distinct from bollinger_z (close z-score),
stochastic (%K), and mfi (volume-weighted RSI).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class CciModel(QuantModel):
    """Long-only CCI oversold strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 25,
        tilt: float = 0.5,
        max_cci: float = -100.0,
        scale: float = 100.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if max_cci >= 0:
            raise ValueError("max_cci must be negative (oversold ceiling)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_cci = max_cci
        self._scale = scale

    @property
    def name(self) -> str:
        return "cci"

    @staticmethod
    def _typical(bar) -> float | None:
        h = float(getattr(bar, "high", bar.close) or bar.close)
        l = float(getattr(bar, "low", bar.close) or bar.close)
        c = float(bar.close)
        if h <= 0 or l <= 0 or c <= 0:
            return None
        return (h + l + c) / 3.0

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
        typs = [self._typical(b) for b in bars[-need:]]
        if any(t is None for t in typs):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        assert all(t is not None for t in typs)
        vals = [float(t) for t in typs]  # type: ignore[arg-type]
        sma = sum(vals) / len(vals)
        mad = sum(abs(v - sma) for v in vals) / len(vals)
        if mad <= 1e-18:
            cci = 0.0
        else:
            cci = (vals[-1] - sma) / (0.015 * mad)
        if cci > self._max_cci:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_cci - cci) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cci": cci,
                "hard": hard,
                "tilt": self._tilt,
                "max_cci": self._max_cci,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
