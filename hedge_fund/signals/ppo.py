"""Percentage Price Oscillator — OHLC only (Futu-safe).

PPO = 100 × (EMA_fast − EMA_slow) / EMA_slow. Long when PPO is *above*
a floor (relative EMA gap strength), distinct from ema_spread (absolute gap)
and MACD hist (signal-lagged absolute).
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


class PpoModel(QuantModel):
    """Long-only positive PPO strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        fast_days: int = 12,
        slow_days: int = 26,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_ppo: float = 0.0,
        scale: float = 2.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast_days < 2 or slow_days <= fast_days:
            raise ValueError("need 2 <= fast < slow")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast_days = fast_days
        self._slow_days = slow_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_ppo = min_ppo
        self._scale = scale

    @property
    def name(self) -> str:
        return "ppo"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow_days + 5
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
        fast = _ema(closes, self._fast_days)[-1]
        slow = _ema(closes, self._slow_days)[-1]
        if slow <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_slow"},
            )
        ppo = 100.0 * (fast - slow) / slow
        if ppo < self._min_ppo:
            hard = 0.0
        else:
            hard = min(1.0, (ppo - self._min_ppo) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ppo": ppo,
                "hard": hard,
                "tilt": self._tilt,
                "min_ppo": self._min_ppo,
                "scale": self._scale,
                "fast_days": self._fast_days,
                "slow_days": self._slow_days,
            },
        )
