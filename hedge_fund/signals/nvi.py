"""Negative Volume Index — OHLC+volume (Futu-safe).

NVI accumulates close returns only on down-volume days. Long when the
lookback NVI change is *above* a floor (smart-money accumulation on quiet
days), distinct from OBV (all-volume signed) and volume_trend.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class NviModel(QuantModel):
    """Long-only Negative Volume Index strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_nvi_chg: float = 0.0,
        scale: float = 0.05,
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
        self._min_nvi_chg = min_nvi_chg
        self._scale = scale

    @property
    def name(self) -> str:
        return "nvi"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 10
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
        nvi = 1000.0
        series = [nvi]
        for i in range(1, len(bars)):
            prev = bars[i - 1]
            cur = bars[i]
            pv = float(getattr(prev, "volume", 0) or 0)
            cv = float(getattr(cur, "volume", 0) or 0)
            pc = float(prev.close)
            cc = float(cur.close)
            if pc > 1e-12 and cv < pv:
                nvi *= cc / pc
            series.append(nvi)
        if len(series) <= self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_nvi"},
            )
        base = series[-self._lookback_days - 1]
        if base <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_base"},
            )
        chg = series[-1] / base - 1.0
        if chg < self._min_nvi_chg:
            hard = 0.0
        else:
            hard = min(1.0, (chg - self._min_nvi_chg) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "nvi": series[-1],
                "nvi_chg": chg,
                "hard": hard,
                "tilt": self._tilt,
                "min_nvi_chg": self._min_nvi_chg,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
