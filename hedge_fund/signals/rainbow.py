"""Rainbow SMA stack alignment — OHLC-only (Futu-safe).

Long when short SMAs stack above longer ones (SMA5>SMA8>SMA13>SMA21>SMA34)
with strength from average pairwise spread / price. Distinct from alligator
(SMMA), ema_spread, and tema.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel

_PERIODS = (5, 8, 13, 21, 34)


def _sma(vals: list[float], period: int) -> float | None:
    if len(vals) < period:
        return None
    return sum(vals[-period:]) / period


class RainbowModel(QuantModel):
    """Long-only rainbow SMA stack strength."""

    investment_approach = "long_only"
    horizon_days = 34

    def __init__(
        self,
        *,
        min_bars: int = 50,
        tilt: float = 0.5,
        min_spread: float = 0.0,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_spread = min_spread
        self._scale = scale

    @property
    def name(self) -> str:
        return "rainbow"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(_PERIODS) + 10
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
        smas = [_sma(closes, p) for p in _PERIODS]
        if any(s is None for s in smas):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "sma_undefined"},
            )
        c = closes[-1]
        if c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        aligned = all(smas[i] > smas[i + 1] for i in range(len(smas) - 1))
        # average adjacent spread / price
        spreads = [(smas[i] - smas[i + 1]) / c for i in range(len(smas) - 1)]
        avg_spread = sum(spreads) / len(spreads)
        if not aligned or avg_spread < self._min_spread:
            hard = 0.0
        else:
            hard = min(1.0, (avg_spread - self._min_spread) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "avg_spread": avg_spread,
                "aligned": aligned,
                "hard": hard,
                "tilt": self._tilt,
                "min_spread": self._min_spread,
                "scale": self._scale,
            },
        )
