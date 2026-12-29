"""MACD histogram — OHLC only (Futu-safe).

MACD = EMA(fast) − EMA(slow); signal = EMA(MACD); hist = MACD − signal.
Long when histogram is *below* a ceiling (momentum washout / turn-up zone),
distinct from ema_spread (raw fast/slow gap) and return_accel (close ROCs).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(values: list[float], span: int) -> list[float]:
    if not values:
        return []
    alpha = 2.0 / (span + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


class MacdModel(QuantModel):
    """Long-only MACD histogram oversold (negative hist) strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        fast_days: int = 12,
        slow_days: int = 26,
        signal_days: int = 9,
        min_bars: int = 40,
        tilt: float = 0.5,
        max_hist: float = 0.0,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast_days < 2 or slow_days <= fast_days or signal_days < 2:
            raise ValueError("need 2 <= fast < slow and signal >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast_days = fast_days
        self._slow_days = slow_days
        self._signal_days = signal_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_hist = max_hist
        self._scale = scale

    @property
    def name(self) -> str:
        return "macd"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow_days + self._signal_days + 5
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
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        # Normalize by last close so hist is dimensionless.
        px = [c / closes[-1] for c in closes]
        fast = _ema(px, self._fast_days)
        slow = _ema(px, self._slow_days)
        macd_line = [f - s for f, s in zip(fast, slow)]
        signal = _ema(macd_line, self._signal_days)
        hist = macd_line[-1] - signal[-1]
        if hist > self._max_hist:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_hist - hist) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "hist": hist,
                "hard": hard,
                "tilt": self._tilt,
                "max_hist": self._max_hist,
                "scale": self._scale,
                "fast_days": self._fast_days,
                "slow_days": self._slow_days,
                "signal_days": self._signal_days,
            },
        )
