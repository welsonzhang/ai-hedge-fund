"""EMA spread — OHLC only (Futu-safe).

Long when the fast EMA sits above the slow EMA; conviction scales with the
relative spread. Distinct from plain momentum (no total return) and from
sma_distance (dual EMA, not level vs single SMA).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class EmaSpreadModel(QuantModel):
    """Long-only fast-minus-slow EMA spread strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        fast_days: int = 12,
        slow_days: int = 26,
        min_bars: int = 40,
        tilt: float = 0.5,
        scale: float = 0.03,
        require_positive: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast_days < 2 or slow_days <= fast_days:
            raise ValueError("need 2 <= fast_days < slow_days")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast_days = fast_days
        self._slow_days = slow_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._require_positive = require_positive

    @property
    def name(self) -> str:
        return "ema_spread"

    @staticmethod
    def _ema(closes: list[float], span: int) -> float | None:
        if len(closes) < span or any(c <= 0 for c in closes):
            return None
        alpha = 2.0 / (span + 1.0)
        ema = closes[0]
        for c in closes[1:]:
            ema = alpha * c + (1.0 - alpha) * ema
        return ema

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow_days * 3
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 2)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, self._slow_days + 5):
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
        fast = self._ema(closes, self._fast_days)
        slow = self._ema(closes, self._slow_days)
        last = closes[-1]
        if fast is None or slow is None or last <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ema_failed"},
            )
        spread = (fast - slow) / last
        if self._require_positive and spread <= 0:
            hard = 0.0
        else:
            hard = min(1.0, max(0.0, spread / self._scale))
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "fast": fast,
                "slow": slow,
                "spread": spread,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
            },
        )
