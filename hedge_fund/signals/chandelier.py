"""Chandelier exit proximity — OHLC-only (Futu-safe).

Long when close is near the N-day high minus ATR×mult trailing stop (i.e. still
above the chandelier and close to the high), distinct from supertrend, atr,
donchian, and psar.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _atr(highs: list[float], lows: list[float], closes: list[float], period: int) -> float | None:
    if len(closes) < period + 1:
        return None
    trs = []
    for i in range(1, len(closes)):
        tr = max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1]))
        trs.append(tr)
    if len(trs) < period:
        return None
    return sum(trs[-period:]) / period


class ChandelierModel(QuantModel):
    """Long-only Chandelier proximity strength."""

    investment_approach = "long_only"
    horizon_days = 22

    def __init__(
        self,
        *,
        lookback_days: int = 22,
        atr_mult: float = 3.0,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_headroom: float = 0.0,
        scale: float = 0.05,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if atr_mult <= 0:
            raise ValueError("atr_mult must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._atr_mult = atr_mult
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_headroom = min_headroom
        self._scale = scale

    @property
    def name(self) -> str:
        return "chandelier"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 15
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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        closes = [float(b.close) for b in bars]
        atr = _atr(highs, lows, closes, self._lookback_days)
        hh = max(highs[-self._lookback_days :])
        c = closes[-1]
        if atr is None or c < 1e-12 or hh < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "atr_undefined"},
            )
        stop = hh - self._atr_mult * atr
        # headroom: how far above stop as fraction of price; require above stop
        headroom = (c - stop) / c
        if headroom < self._min_headroom:
            hard = 0.0
        else:
            hard = min(1.0, (headroom - self._min_headroom) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "headroom": headroom,
                "stop": stop,
                "hh": hh,
                "atr": atr,
                "hard": hard,
                "tilt": self._tilt,
                "min_headroom": self._min_headroom,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
