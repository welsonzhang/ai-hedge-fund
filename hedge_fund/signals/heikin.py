"""Heikin-Ashi momentum — OHLC-only (Futu-safe).

Build HA candles; long when recent HA close ROC is *above* a floor (smoothed
trend persistence), distinct from raw close momentum, qstick (body sum), and
BOP ((C−O)/(H−L)).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ha_closes(bars: list) -> list[float]:
    ha_c: list[float] = []
    ha_o: list[float] = []
    for i, b in enumerate(bars):
        o = float(getattr(b, "open", b.close) or b.close)
        h = float(getattr(b, "high", b.close) or b.close)
        l = float(getattr(b, "low", b.close) or b.close)
        c = float(b.close)
        hc = (o + h + l + c) / 4.0
        if i == 0:
            ho = (o + c) / 2.0
        else:
            ho = (ha_o[-1] + ha_c[-1]) / 2.0
        ha_o.append(ho)
        ha_c.append(hc)
    return ha_c


class HeikinModel(QuantModel):
    """Long-only Heikin-Ashi close momentum."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_roc: float = 0.0,
        scale: float = 0.08,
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
        self._min_roc = min_roc
        self._scale = scale

    @property
    def name(self) -> str:
        return "heikin"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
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
        ha = _ha_closes(bars)
        if len(ha) <= self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ha_undefined"},
            )
        base = ha[-(self._lookback_days + 1)]
        if abs(base) < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_base"},
            )
        roc = (ha[-1] - base) / abs(base)
        if roc < self._min_roc:
            hard = 0.0
        else:
            hard = min(1.0, (roc - self._min_roc) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "roc": roc,
                "hard": hard,
                "tilt": self._tilt,
                "min_roc": self._min_roc,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
