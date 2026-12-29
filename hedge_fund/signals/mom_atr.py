"""Momentum / ATR — OHLC-only (Futu-safe).

Score = lookback return / ATR%. Long when score exceeds a floor.
Distinct from atr_ratio, atr_breakout, residual_sharpe, and momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _atr_pct(highs: list[float], lows: list[float], closes: list[float], period: int) -> float | None:
    n = len(closes)
    if period < 2 or n < period + 1:
        return None
    trs = []
    for i in range(n - period, n):
        prev = closes[i - 1]
        tr = max(highs[i] - lows[i], abs(highs[i] - prev), abs(lows[i] - prev))
        trs.append(tr)
    atr = sum(trs) / period
    if closes[-1] <= 0:
        return None
    return atr / closes[-1]


class MomAtrModel(QuantModel):
    """Long-only high momentum/ATR strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        mom_days: int = 20,
        atr_days: int = 14,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_score: float = 0.5,
        scale: float = 2.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if mom_days < 2 or atr_days < 2:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._mom_days = mom_days
        self._atr_days = atr_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_score = min_score
        self._scale = scale

    @property
    def name(self) -> str:
        return "mom_atr"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._mom_days, self._atr_days) + 20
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
        highs = [float(b.high) for b in bars]
        lows = [float(b.low) for b in bars]
        closes = [float(b.close) for b in bars]
        atrp = _atr_pct(highs, lows, closes, self._atr_days)
        if atrp is None or atrp <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "atr_undefined"},
            )
        base = closes[-(self._mom_days + 1)]
        if base <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ret_undefined"},
            )
        ret = closes[-1] / base - 1.0
        score = ret / atrp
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
                "score": score,
                "ret": ret,
                "atr_pct": atrp,
                "hard": hard,
                "tilt": self._tilt,
                "min_score": self._min_score,
                "scale": self._scale,
                "mom_days": self._mom_days,
                "atr_days": self._atr_days,
            },
        )
