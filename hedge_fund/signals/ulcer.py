"""Ulcer Index comfort — OHLC-only (Futu-safe).

Ulcer = sqrt(mean(drawdown_pct^2)) from rolling peak. Long when lookback return
is positive *and* ulcer is *below* a ceiling (smooth uptrend), distinct from
hv_rank, atr_ratio, and max_drawdown risk filters.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ulcer(closes: list[float]) -> float | None:
    if len(closes) < 2:
        return None
    peak = closes[0]
    sq = 0.0
    for c in closes:
        if c > peak:
            peak = c
        dd = 100.0 * (c - peak) / peak if peak > 1e-12 else 0.0
        sq += dd * dd
    return sqrt(sq / len(closes))


class UlcerModel(QuantModel):
    """Long-only low-ulcer positive-return strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 30,
        tilt: float = 0.5,
        max_ulcer: float = 5.0,
        scale: float = 5.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 3:
            raise ValueError("lookback_days must be >= 3")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_ulcer = max_ulcer
        self._scale = scale

    @property
    def name(self) -> str:
        return "ulcer"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 10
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
        window = closes[-self._lookback_days :]
        u = _ulcer(window)
        if u is None or window[0] < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ulcer_undefined"},
            )
        ret = window[-1] / window[0] - 1.0
        if ret <= 0 or u >= self._max_ulcer:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_ulcer - u) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ulcer": u,
                "ret": ret,
                "hard": hard,
                "tilt": self._tilt,
                "max_ulcer": self._max_ulcer,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
