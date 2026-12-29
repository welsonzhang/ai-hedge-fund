"""Vortex Indicator — OHLC only (Futu-safe).

VI+ / VI− from summed |high−prev_low| / |low−prev_high| over true range.
Long when VI+ − VI− is *above* a floor (positive vortex trend), distinct
from ADX (DI magnitude) and Aroon (time-since-high).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class VortexModel(QuantModel):
    """Long-only Vortex (VI+ − VI−) strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_diff: float = 0.0,
        scale: float = 0.3,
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
        self._min_diff = min_diff
        self._scale = scale

    @property
    def name(self) -> str:
        return "vortex"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 2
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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        if any(c <= 0 or h <= 0 or l <= 0 for c, h, l in zip(closes, highs, lows)):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        vm_plus = 0.0
        vm_minus = 0.0
        tr_sum = 0.0
        for i in range(-self._lookback_days, 0):
            idx = len(bars) + i
            prev = idx - 1
            vm_plus += abs(highs[idx] - lows[prev])
            vm_minus += abs(lows[idx] - highs[prev])
            tr_sum += max(
                highs[idx] - lows[idx],
                abs(highs[idx] - closes[prev]),
                abs(lows[idx] - closes[prev]),
            )
        if tr_sum <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_tr"},
            )
        vip = vm_plus / tr_sum
        vim = vm_minus / tr_sum
        diff = vip - vim
        if diff < self._min_diff:
            hard = 0.0
        else:
            hard = min(1.0, (diff - self._min_diff) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vip": vip,
                "vim": vim,
                "diff": diff,
                "hard": hard,
                "tilt": self._tilt,
                "min_diff": self._min_diff,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
