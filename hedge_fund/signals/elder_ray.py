"""Elder Ray Bull Power — OHLC only (Futu-safe).

Bull Power = high − EMA(close). Long when Bull Power is *above* a floor
(buyers lifting highs vs the trend EMA), distinct from ema_spread (close−EMA
gap) and ATR breakout (near-high + vol expansion).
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


class ElderRayModel(QuantModel):
    """Long-only Elder Ray Bull Power strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 13,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_bull: float = 0.0,
        scale: float = 0.03,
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
        self._min_bull = min_bull
        self._scale = scale

    @property
    def name(self) -> str:
        return "elder_ray"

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
        closes = [float(b.close) for b in bars]
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        if any(c <= 0 or h <= 0 for c, h in zip(closes, highs)):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        ema = _ema(closes, self._lookback_days)[-1]
        if ema <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_ema"},
            )
        # Dimensionless bull power vs EMA.
        bull = (highs[-1] - ema) / ema
        if bull < self._min_bull:
            hard = 0.0
        else:
            hard = min(1.0, (bull - self._min_bull) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "bull": bull,
                "ema": ema,
                "hard": hard,
                "tilt": self._tilt,
                "min_bull": self._min_bull,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
