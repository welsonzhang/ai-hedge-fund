"""Williams Gator Oscillator — OHLC-only (Futu-safe).

Upper = |Jaw − Teeth|, Lower = |Teeth − Lips| from causal SMMA stack. Long
when both expand vs prior bar (awakening), distinct from alligator alignment,
ema_spread, and ADX.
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


class GatorModel(QuantModel):
    """Long-only Gator expansion strength."""

    investment_approach = "long_only"
    horizon_days = 13

    def __init__(
        self,
        *,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_expand: float = 0.0,
        scale: float = 0.005,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_expand = min_expand
        self._scale = scale

    @property
    def name(self) -> str:
        return "gator"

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
        if len(jaw) < 2 or len(teeth) < 2 or len(lips) < 2:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "smma_undefined"},
            )
        px = float(bars[-1].close)
        if px < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_close"},
            )
        up = abs(jaw[-1] - teeth[-1]) / px
        lo = abs(teeth[-1] - lips[-1]) / px
        up_prev = abs(jaw[-2] - teeth[-2]) / px
        lo_prev = abs(teeth[-2] - lips[-2]) / px
        expand = min(up - up_prev, lo - lo_prev)
        if expand < self._min_expand:
            hard = 0.0
        else:
            hard = min(1.0, (expand - self._min_expand) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "expand": expand,
                "upper": up,
                "lower": lo,
                "hard": hard,
                "tilt": self._tilt,
                "min_expand": self._min_expand,
                "scale": self._scale,
            },
        )
