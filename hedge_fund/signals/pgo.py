"""Pretty Good Oscillator — OHLC-only (Futu-safe).

PGO = (Close − SMA(n)) / ATR(n). Long when PGO is *above* a floor (close
well above mean vs recent range), distinct from bollinger_z (σ-normalized),
sma_distance (raw % gap), and atr_ratio (range level only).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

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


class PgoModel(QuantModel):
    """Long-only Pretty Good Oscillator strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_pgo: float = 0.0,
        scale: float = 1.5,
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
        self._min_pgo = min_pgo
        self._scale = scale

    @property
    def name(self) -> str:
        return "pgo"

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
        window = bars[-self._lookback_days :]
        closes = [float(b.close) for b in window]
        sma = sum(closes) / len(closes)
        atr = _atr(bars, self._lookback_days)
        if atr < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_atr"},
            )
        pgo = (closes[-1] - sma) / atr
        if pgo < self._min_pgo:
            hard = 0.0
        else:
            hard = min(1.0, (pgo - self._min_pgo) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "pgo": pgo,
                "hard": hard,
                "tilt": self._tilt,
                "min_pgo": self._min_pgo,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
