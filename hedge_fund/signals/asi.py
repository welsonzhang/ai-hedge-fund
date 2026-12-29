"""Accumulative Swing Index — OHLC-only (Futu-safe).

ASI accumulates Wilder's Swing Index. Long when recent ASI Δ / price is
*above* a floor (accumulating swing strength), distinct from WAD (true-range
accumulation), qstick (body sum), and BOP.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _swing_index(prev, cur, limit_move: float = 0.0) -> float:
    """Wilder SI for one bar; limit_move unused (daily stocks ≈ 0)."""
    o1 = float(prev.open if getattr(prev, "open", None) is not None else prev.close)
    c1 = float(prev.close)
    o = float(cur.open if getattr(cur, "open", None) is not None else cur.close)
    h = float(getattr(cur, "high", cur.close) or cur.close)
    l = float(getattr(cur, "low", cur.close) or cur.close)
    c = float(cur.close)
    tr = max(abs(h - c1), abs(l - c1), abs(h - l))
    if tr < 1e-12:
        return 0.0
    k = max(abs(h - c1), abs(l - c1))
    r_candidates = [
        abs(h - c1) - 0.5 * abs(l - c1) + 0.25 * abs(c1 - o1),
        abs(l - c1) - 0.5 * abs(h - c1) + 0.25 * abs(c1 - o1),
        abs(h - l) + 0.25 * abs(c1 - o1),
    ]
    # Pick R matching the largest of |H-C1|, |L-C1|, |H-L|
    if abs(h - c1) >= abs(l - c1) and abs(h - c1) >= abs(h - l):
        r = r_candidates[0]
    elif abs(l - c1) >= abs(h - c1) and abs(l - c1) >= abs(h - l):
        r = r_candidates[1]
    else:
        r = r_candidates[2]
    if abs(r) < 1e-12:
        return 0.0
    # Classic SI uses 50 * (C-C1 + 0.5*(C-O) + 0.25*(C1-O1)) / R * K/T
    # with T often a limit; use K as T proxy for equities.
    t = k if k > 1e-12 else tr
    body = (c - c1) + 0.5 * (c - o) + 0.25 * (c1 - o1)
    return 50.0 * body / r * (k / t)


class AsiModel(QuantModel):
    """Long-only Accumulative Swing Index momentum."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_delta: float = 0.0,
        scale: float = 10.0,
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
        self._min_delta = min_delta
        self._scale = scale

    @property
    def name(self) -> str:
        return "asi"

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
        asi = 0.0
        series = [0.0]
        for i in range(1, len(bars)):
            asi += _swing_index(bars[i - 1], bars[i])
            series.append(asi)
        px = float(bars[-1].close)
        if px < 1e-12 or len(series) <= self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "asi_undefined"},
            )
        delta = (series[-1] - series[-(self._lookback_days + 1)]) / px
        if delta < self._min_delta:
            hard = 0.0
        else:
            hard = min(1.0, (delta - self._min_delta) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "delta": delta,
                "hard": hard,
                "tilt": self._tilt,
                "min_delta": self._min_delta,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
