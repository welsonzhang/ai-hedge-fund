"""Waddah Attar Explosion — OHLC-only (Futu-safe).

MACD histogram vs Bollinger bandwidth (explosion line). Long when
histogram is *above* explosion *and* positive, distinct from macd,
bb_pctb, ttm_squeeze, and force_index.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema_series(vals: list[float], period: int) -> list[float]:
    if not vals or period < 1:
        return []
    alpha = 2.0 / (period + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


def _bb_width(closes: list[float], period: int, mult: float) -> float | None:
    if len(closes) < period:
        return None
    window = closes[-period:]
    mid = sum(window) / period
    var = sum((x - mid) ** 2 for x in window) / period
    sd = sqrt(var)
    return 2.0 * mult * sd


def _waddah(
    closes: list[float],
    fast: int,
    slow: int,
    signal: int,
    bb_period: int,
    bb_mult: float,
    sens: float,
) -> tuple[float, float] | None:
    if len(closes) < max(slow, bb_period) + signal + 5:
        return None
    fast_e = _ema_series(closes, fast)
    slow_e = _ema_series(closes, slow)
    macd = [f - s for f, s in zip(fast_e, slow_e)]
    sig = _ema_series(macd, signal)
    if len(macd) < 2 or len(sig) < 2:
        return None
    hist = macd[-1] - sig[-1]
    prev = macd[-2] - sig[-2]
    trend = (hist - prev) * sens
    width = _bb_width(closes, bb_period, bb_mult)
    if width is None:
        return None
    return trend, width


class WaddahModel(QuantModel):
    """Long-only Waddah Attar Explosion strength."""

    investment_approach = "long_only"
    horizon_days = 26

    def __init__(
        self,
        *,
        fast: int = 20,
        slow: int = 40,
        signal: int = 9,
        bb_period: int = 20,
        bb_mult: float = 2.0,
        sens: float = 150.0,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_excess: float = 0.0,
        scale: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast < 2 or slow <= fast or signal < 2 or bb_period < 2:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast = fast
        self._slow = slow
        self._signal = signal
        self._bb_period = bb_period
        self._bb_mult = bb_mult
        self._sens = sens
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_excess = min_excess
        self._scale = scale

    @property
    def name(self) -> str:
        return "waddah"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._slow, self._bb_period) + self._signal + 20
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
        out = _waddah(
            closes, self._fast, self._slow, self._signal,
            self._bb_period, self._bb_mult, self._sens,
        )
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "waddah_undefined"},
            )
        trend, explosion = out
        c = closes[-1]
        # Normalize excess by price so scale is dimensionless-ish
        excess = (trend - explosion) / c if c > 1e-12 else 0.0
        if trend <= 0 or excess < self._min_excess:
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
                "trend": trend,
                "explosion": explosion,
                "excess": excess,
                "hard": hard,
                "tilt": self._tilt,
                "min_excess": self._min_excess,
                "scale": self._scale,
            },
        )
