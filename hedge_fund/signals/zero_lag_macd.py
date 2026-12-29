"""Zero-lag MACD — OHLC-only (Futu-safe).

Ehlers-style zero-lag EMA on close, then MACD (fast−slow) vs signal.
Long when histogram is positive and rising. Distinct from macd, ppo,
and waddah (no Bollinger explosion line).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(vals: list[float], period: int) -> list[float]:
    if not vals or period < 1:
        return []
    alpha = 2.0 / (period + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


def _zlema(vals: list[float], period: int) -> list[float]:
    """Zero-lag EMA: EMA(2*price - price[lag])."""
    if period < 2 or len(vals) < period:
        return []
    lag = (period - 1) // 2
    de_lagged = []
    for i, v in enumerate(vals):
        ref = vals[i - lag] if i >= lag else vals[0]
        de_lagged.append(2.0 * v - ref)
    return _ema(de_lagged, period)


def _zl_macd(
    closes: list[float],
    fast: int,
    slow: int,
    signal: int,
) -> tuple[float, float] | None:
    need = slow + signal + 5
    if len(closes) < need or fast < 2 or slow <= fast or signal < 2:
        return None
    zf = _zlema(closes, fast)
    zs = _zlema(closes, slow)
    n = min(len(zf), len(zs))
    if n < signal + 2:
        return None
    macd = [a - b for a, b in zip(zf[-n:], zs[-n:])]
    sig = _ema(macd, signal)
    if len(macd) < 2 or len(sig) < 2:
        return None
    hist = macd[-1] - sig[-1]
    prev = macd[-2] - sig[-2]
    return hist, hist - prev


class ZeroLagMacdModel(QuantModel):
    """Long-only zero-lag MACD histogram strength."""

    investment_approach = "long_only"
    horizon_days = 26

    def __init__(
        self,
        *,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_hist: float = 0.0,
        scale: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast < 2 or slow <= fast or signal < 2:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast = fast
        self._slow = slow
        self._signal = signal
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_hist = min_hist
        self._scale = scale

    @property
    def name(self) -> str:
        return "zero_lag_macd"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow + self._signal + 30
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
        out = _zl_macd(closes, self._fast, self._slow, self._signal)
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "macd_undefined"},
            )
        hist, delta = out
        # Require positive rising hist; score by hist magnitude vs price.
        px = closes[-1]
        if px <= 0 or hist < self._min_hist or delta <= 0:
            hard = 0.0
            norm = 0.0
        else:
            norm = hist / px
            hard = min(1.0, norm / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "hist": hist,
                "delta": delta,
                "norm": norm if px > 0 else 0.0,
                "hard": hard,
                "tilt": self._tilt,
                "min_hist": self._min_hist,
                "scale": self._scale,
                "fast": self._fast,
                "slow": self._slow,
                "signal": self._signal,
            },
        )
