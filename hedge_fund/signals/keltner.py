"""Keltner channel breakout — OHLC only (Futu-safe).

Mid = EMA(close); band = mid ± atr_mult × ATR. Long when close is *above*
the upper band (vol-scaled breakout), distinct from bollinger_z (std bands)
and atr_breakout (near-high + ATR expansion without EMA mid).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(values: list[float], span: int) -> list[float]:
    alpha = 2.0 / (span + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


def _atr(highs: list[float], lows: list[float], closes: list[float], span: int) -> float:
    trs: list[float] = []
    for i in range(1, len(closes)):
        tr = max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i - 1]),
            abs(lows[i] - closes[i - 1]),
        )
        trs.append(tr)
    if not trs:
        return 0.0
    # Wilder-ish EMA of TR
    alpha = 1.0 / span
    atr = trs[0]
    for t in trs[1:]:
        atr = alpha * t + (1.0 - alpha) * atr
    return atr


class KeltnerModel(QuantModel):
    """Long-only Keltner upper-band breakout strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        atr_mult: float = 1.5,
        min_bars: int = 30,
        tilt: float = 0.5,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if atr_mult <= 0:
            raise ValueError("atr_mult must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._atr_mult = atr_mult
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale

    @property
    def name(self) -> str:
        return "keltner"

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
        mid = _ema(closes, self._lookback_days)[-1]
        atr = _atr(highs, lows, closes, self._lookback_days)
        if atr <= 1e-12 or mid <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_atr"},
            )
        upper = mid + self._atr_mult * atr
        close = closes[-1]
        # Excess above upper as fraction of mid.
        excess = (close - upper) / mid
        if excess <= 0:
            hard = 0.0
        else:
            hard = min(1.0, excess / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "mid": mid,
                "upper": upper,
                "atr": atr,
                "excess": excess,
                "hard": hard,
                "tilt": self._tilt,
                "atr_mult": self._atr_mult,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
