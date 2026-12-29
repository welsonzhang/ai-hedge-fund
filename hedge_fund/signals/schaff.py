"""Schaff Trend Cycle — OHLC only (Futu-safe).

STC = double-smoothed stochastic of a MACD line. Long when STC is *below*
a ceiling (cycle washout), distinct from raw macd (EMA gap) and stochastic
(%K of price range).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema_series(values: list[float], span: int) -> list[float]:
    if not values:
        return []
    alpha = 2.0 / (span + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(alpha * v + (1 - alpha) * out[-1])
    return out


def _stoch_series(values: list[float], period: int) -> list[float]:
    out: list[float] = []
    for i in range(len(values)):
        if i + 1 < period:
            out.append(0.5)
            continue
        window = values[i + 1 - period : i + 1]
        lo, hi = min(window), max(window)
        span = hi - lo
        out.append(0.5 if span <= 1e-12 else (values[i] - lo) / span)
    return out


class SchaffModel(QuantModel):
    """Long-only Schaff Trend Cycle oversold strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        fast_days: int = 23,
        slow_days: int = 50,
        cycle_days: int = 10,
        smooth_days: int = 3,
        min_bars: int = 80,
        tilt: float = 0.5,
        max_stc: float = 0.25,
        scale: float = 0.25,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast_days < 2 or slow_days <= fast_days:
            raise ValueError("need 2 <= fast_days < slow_days")
        if cycle_days < 2 or smooth_days < 1:
            raise ValueError("cycle_days/smooth_days invalid")
        if not 0.0 < max_stc < 1.0:
            raise ValueError("max_stc must be in (0, 1)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast_days = fast_days
        self._slow_days = slow_days
        self._cycle_days = cycle_days
        self._smooth_days = smooth_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_stc = max_stc
        self._scale = scale

    @property
    def name(self) -> str:
        return "schaff"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow_days + self._cycle_days * 2 + 10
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
        fast = _ema_series(closes, self._fast_days)
        slow = _ema_series(closes, self._slow_days)
        macd = [f - s for f, s in zip(fast, slow)]
        k1 = _stoch_series(macd, self._cycle_days)
        d1 = _ema_series(k1, self._smooth_days)
        k2 = _stoch_series(d1, self._cycle_days)
        stc = _ema_series(k2, self._smooth_days)[-1]
        if stc > self._max_stc:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_stc - stc) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "stc": stc,
                "hard": hard,
                "tilt": self._tilt,
                "max_stc": self._max_stc,
                "scale": self._scale,
                "fast_days": self._fast_days,
                "slow_days": self._slow_days,
                "cycle_days": self._cycle_days,
            },
        )
