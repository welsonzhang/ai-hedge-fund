"""Williams Alligator alignment — OHLC-only (Futu-safe).

Jaw/Teeth/Lips = SMMA of median price at 13/8/5 with 8/5/3 offsets (use
causal SMMA without future offset). Long when Lips > Teeth > Jaw (awakened
uptrend), distinct from ema_spread, ichimoku TK, and donchian.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _smma(vals: list[float], period: int) -> list[float]:
    if len(vals) < period:
        return []
    out = [0.0] * len(vals)
    out[period - 1] = sum(vals[:period]) / period
    for i in range(period, len(vals)):
        out[i] = (out[i - 1] * (period - 1) + vals[i]) / period
    return out


class AlligatorModel(QuantModel):
    """Long-only Alligator lips>teeth>jaw strength."""

    investment_approach = "long_only"
    horizon_days = 13

    def __init__(
        self,
        *,
        min_bars: int = 40,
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
        return "alligator"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._min_bars + 20
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        med = []
        for b in bars:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            med.append(0.5 * (h + l))
        jaw = _smma(med, 13)
        teeth = _smma(med, 8)
        lips = _smma(med, 5)
        if not jaw or not teeth or not lips:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "smma_undefined"},
            )
        j, t, lip = jaw[-1], teeth[-1], lips[-1]
        px = float(bars[-1].close)
        if px < 1e-12 or not (lip > t > j):
            hard = 0.0
            spread = 0.0
        else:
            spread = (lip - j) / px
            if spread < self._min_spread:
                hard = 0.0
            else:
                hard = min(1.0, (spread - self._min_spread) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "spread": spread,
                "hard": hard,
                "tilt": self._tilt,
                "min_spread": self._min_spread,
                "scale": self._scale,
                "aligned": bool(lip > t > j),
            },
        )
