"""Chande Momentum Oscillator — OHLC only (Futu-safe).

CMO = 100 · (sum_up − sum_down) / (sum_up + sum_down) over lookback.
Long when CMO is *above* a floor (positive momentum thrust), distinct from
rsi_osc (Wilder RS) and raw roc (single-period return).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class CmoModel(QuantModel):
    """Long-only Chande Momentum Oscillator strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        min_cmo: float = 0.0,
        scale: float = 50.0,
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
        self._min_cmo = min_cmo
        self._scale = scale

    @property
    def name(self) -> str:
        return "cmo"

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
        if any(c <= 0 for c in closes[-self._lookback_days - 1 :]):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        diffs = [
            closes[i] - closes[i - 1]
            for i in range(len(closes) - self._lookback_days, len(closes))
        ]
        sum_up = sum(d for d in diffs if d > 0)
        sum_dn = sum(-d for d in diffs if d < 0)
        denom = sum_up + sum_dn
        if denom <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat"},
            )
        cmo = 100.0 * (sum_up - sum_dn) / denom
        if cmo < self._min_cmo:
            hard = 0.0
        else:
            hard = min(1.0, (cmo - self._min_cmo) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cmo": cmo,
                "hard": hard,
                "tilt": self._tilt,
                "min_cmo": self._min_cmo,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
