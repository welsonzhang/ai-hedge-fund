"""Vol-scaled CLV — OHLC-only (Futu-safe).

CLV divided by short ATR% (prefer strong closes in quiet ranges).
Distinct from closing_strength, clv_trend, clv_volume, atr_squeeze_mom,
and vol_contraction.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _atr_pct(bars, window: int) -> float:
    if len(bars) < window + 1:
        return 0.0
    trs = []
    for i in range(-window, 0):
        h = float(bars[i].high)
        l = float(bars[i].low)
        prev = float(bars[i - 1].close)
        trs.append(max(h - l, abs(h - prev), abs(l - prev)))
    close = float(bars[-1].close)
    if close <= 0:
        return 0.0
    return (sum(trs) / len(trs)) / close


class VolScaledClvModel(QuantModel):
    """Long when CLV is high relative to recent ATR%."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        atr_days: int = 14,
        min_bars: int = 25,
        tilt: float = 0.5,
        min_score: float = 5.0,
        scale: float = 40.0,
        min_clv: float = 0.1,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if atr_days < 3:
            raise ValueError("atr_days must be >= 3")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._atr_days = atr_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_score = min_score
        self._scale = scale
        self._min_clv = min_clv

    @property
    def name(self) -> str:
        return "vol_scaled_clv"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._atr_days + 5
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
        atrp = _atr_pct(bars, self._atr_days)
        if atrp <= 1e-12 or clv < self._min_clv:
            hard = 0.0
            score = 0.0
        else:
            score = clv / atrp
            if score <= self._min_score:
                hard = 0.0
            else:
                hard = min(1.0, (score - self._min_score) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "clv": clv,
                "atr_pct": atrp,
                "score": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_score": self._min_score,
                "scale": self._scale,
                "atr_days": self._atr_days,
            },
        )
