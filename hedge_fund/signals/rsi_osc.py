"""Wilder RSI oversold bounce — OHLC only (Futu-safe).

Long when RSI(N) is *below* a ceiling (oversold mean-reversion). Distinct from
stochastic (%K in high−low range) and return_accel (half-window return delta).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class RsiOscModel(QuantModel):
    """Long-only Wilder RSI oversold strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        max_rsi: float = 30.0,
        scale: float = 30.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if not 0.0 < max_rsi < 100.0:
            raise ValueError("max_rsi must be in (0, 100)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_rsi = max_rsi
        self._scale = scale

    @property
    def name(self) -> str:
        return "rsi_osc"

    @staticmethod
    def _wilder_rsi(closes: list[float], period: int) -> float | None:
        if len(closes) < period + 1:
            return None
        gains = 0.0
        losses = 0.0
        for i in range(1, period + 1):
            d = closes[i] - closes[i - 1]
            if d >= 0:
                gains += d
            else:
                losses -= d
        avg_gain = gains / period
        avg_loss = losses / period
        for i in range(period + 1, len(closes)):
            d = closes[i] - closes[i - 1]
            gain = d if d > 0 else 0.0
            loss = -d if d < 0 else 0.0
            avg_gain = (avg_gain * (period - 1) + gain) / period
            avg_loss = (avg_loss * (period - 1) + loss) / period
        if avg_loss <= 1e-18:
            return 100.0
        rs = avg_gain / avg_loss
        return 100.0 - (100.0 / (1.0 + rs))

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days * 3
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, self._lookback_days + 1):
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
        rsi = self._wilder_rsi(closes[-(self._lookback_days * 2 + 1) :], self._lookback_days)
        if rsi is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_rsi"},
            )
        if rsi > self._max_rsi:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_rsi - rsi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "rsi": rsi,
                "hard": hard,
                "tilt": self._tilt,
                "max_rsi": self._max_rsi,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
