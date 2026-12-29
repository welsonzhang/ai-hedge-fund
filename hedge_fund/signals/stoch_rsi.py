"""Stochastic RSI — OHLC only (Futu-safe).

Compute RSI over rsi_days, then %K of that RSI over stoch_days. Long when
StochRSI is *below* a ceiling (double-smoothed oversold), distinct from
rsi_osc (raw RSI level) and stochastic (%K of price).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _rsi_series(closes: list[float], period: int) -> list[float]:
    out: list[float] = []
    if len(closes) < period + 1:
        return out
    gains = []
    losses = []
    for i in range(1, len(closes)):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0.0))
        losses.append(max(-d, 0.0))
    # Wilder seed
    avg_g = sum(gains[:period]) / period
    avg_l = sum(losses[:period]) / period
    rs = avg_g / avg_l if avg_l > 1e-12 else (100.0 if avg_g > 0 else 0.0)
    out.append(100.0 - 100.0 / (1.0 + rs) if avg_l > 1e-12 or avg_g > 0 else 50.0)
    for i in range(period, len(gains)):
        avg_g = (avg_g * (period - 1) + gains[i]) / period
        avg_l = (avg_l * (period - 1) + losses[i]) / period
        if avg_l <= 1e-12:
            out.append(100.0 if avg_g > 0 else 50.0)
        else:
            rs = avg_g / avg_l
            out.append(100.0 - 100.0 / (1.0 + rs))
    return out


class StochRsiModel(QuantModel):
    """Long-only Stochastic RSI oversold strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        rsi_days: int = 14,
        stoch_days: int = 14,
        min_bars: int = 40,
        tilt: float = 0.5,
        max_k: float = 0.20,
        scale: float = 0.20,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if rsi_days < 2 or stoch_days < 2:
            raise ValueError("rsi_days/stoch_days must be >= 2")
        if not 0.0 < max_k < 1.0:
            raise ValueError("max_k must be in (0, 1)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._rsi_days = rsi_days
        self._stoch_days = stoch_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_k = max_k
        self._scale = scale

    @property
    def name(self) -> str:
        return "stoch_rsi"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._rsi_days + self._stoch_days + 5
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
        rsi = _rsi_series(closes, self._rsi_days)
        if len(rsi) < self._stoch_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_rsi"},
            )
        window = rsi[-self._stoch_days :]
        lo, hi = min(window), max(window)
        span = hi - lo
        k = 0.5 if span <= 1e-12 else (window[-1] - lo) / span
        if k > self._max_k:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_k - k) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "k": k,
                "rsi": window[-1],
                "hard": hard,
                "tilt": self._tilt,
                "max_k": self._max_k,
                "scale": self._scale,
                "rsi_days": self._rsi_days,
                "stoch_days": self._stoch_days,
            },
        )
