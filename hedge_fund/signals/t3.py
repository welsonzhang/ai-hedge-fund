"""Tillson T3 distance — OHLC-only (Futu-safe).

T3 = GD of GD of GD where GD = EMA·(1+v) − EMA(EMA)·v. Long when
(close − T3) / close is *above* a floor, distinct from tema, dema, and mcginley.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(vals: list[float], span: int) -> list[float]:
    if not vals:
        return []
    alpha = 2.0 / (span + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


def _gd(vals: list[float], span: int, vfactor: float) -> list[float]:
    e1 = _ema(vals, span)
    e2 = _ema(e1, span)
    return [(1.0 + vfactor) * a - vfactor * b for a, b in zip(e1, e2)]


def _t3(closes: list[float], span: int, vfactor: float = 0.7) -> float | None:
    if len(closes) < span * 3:
        return None
    g1 = _gd(closes, span, vfactor)
    g2 = _gd(g1, span, vfactor)
    g3 = _gd(g2, span, vfactor)
    return g3[-1] if g3 else None


class T3Model(QuantModel):
    """Long-only Tillson T3 distance strength."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        lookback_days: int = 5,
        vfactor: float = 0.7,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.04,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._vfactor = vfactor
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "t3"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days * 6 + 10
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
        t = _t3(closes, self._lookback_days, self._vfactor)
        c = closes[-1]
        if t is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "t3_undefined"},
            )
        dist = (c - t) / c
        if dist < self._min_dist:
            hard = 0.0
        else:
            hard = min(1.0, (dist - self._min_dist) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "dist": dist,
                "t3": t,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
