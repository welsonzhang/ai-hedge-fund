"""Relative Vigor Index — OHLC only (Futu-safe).

RVI ≈ SMA(close−open) / SMA(high−low) over lookback (simplified 1-bar form
without 4-period weighted numer/denom). Long when RVI is *above* a floor
(closes dominate the range — vigor), distinct from BOP (same ratio unsmoothed
as conviction) and QStick (C−O washout mean-reversion).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _sma(values: list[float], span: int) -> float:
    window = values[-span:]
    return sum(window) / len(window)


class RviModel(QuantModel):
    """Long-only Relative Vigor Index strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 10,
        min_bars: int = 15,
        tilt: float = 0.5,
        min_rvi: float = 0.0,
        scale: float = 0.5,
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
        self._min_rvi = min_rvi
        self._scale = scale

    @property
    def name(self) -> str:
        return "rvi"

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
        nums: list[float] = []
        dens: list[float] = []
        for b in bars:
            o = float(getattr(b, "open", b.close) or b.close)
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            span = h - l
            if span <= 1e-12:
                continue
            nums.append(c - o)
            dens.append(span)
        if len(nums) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_bars"},
            )
        num = _sma(nums, self._lookback_days)
        den = _sma(dens, self._lookback_days)
        if abs(den) <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_range"},
            )
        rvi = num / den
        if rvi < self._min_rvi:
            hard = 0.0
        else:
            hard = min(1.0, (rvi - self._min_rvi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "rvi": rvi,
                "hard": hard,
                "tilt": self._tilt,
                "min_rvi": self._min_rvi,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
