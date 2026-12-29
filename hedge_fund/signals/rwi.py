"""Random Walk Index — OHLC-only (Futu-safe).

RWI_high = (H − L_n) / (ATR · √n). Long when RWI_high is *above* a floor
(trend stronger than random walk), distinct from ADX, efficiency_ratio, and
donchian breakout.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _atr(bars: list, n: int) -> float:
    if len(bars) < n + 1:
        return 0.0
    trs = []
    for i in range(-n, 0):
        h = float(getattr(bars[i], "high", bars[i].close) or bars[i].close)
        l = float(getattr(bars[i], "low", bars[i].close) or bars[i].close)
        prev = float(bars[i - 1].close)
        trs.append(max(h - l, abs(h - prev), abs(l - prev)))
    return sum(trs) / n if trs else 0.0


class RwiModel(QuantModel):
    """Long-only Random Walk Index high strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_rwi: float = 1.0,
        scale: float = 1.0,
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
        self._min_rwi = min_rwi
        self._scale = scale

    @property
    def name(self) -> str:
        return "rwi"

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
        n = self._lookback_days
        window = bars[-n:]
        h = float(getattr(bars[-1], "high", bars[-1].close) or bars[-1].close)
        lo_n = min(float(getattr(b, "low", b.close) or b.close) for b in window)
        atr = _atr(bars, n)
        denom = atr * sqrt(n)
        if denom < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_atr"},
            )
        rwi = (h - lo_n) / denom
        if rwi < self._min_rwi:
            hard = 0.0
        else:
            hard = min(1.0, (rwi - self._min_rwi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "rwi": rwi,
                "hard": hard,
                "tilt": self._tilt,
                "min_rwi": self._min_rwi,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
