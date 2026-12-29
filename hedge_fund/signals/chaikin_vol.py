"""Chaikin Volatility — OHLC-only (Futu-safe).

CV = (EMA(H−L, n) − EMA(H−L, n)_lag) / EMA(H−L, n)_lag. Long when CV is
*below* a ceiling (range contraction / squeeze unwind setup), distinct from
vol_contraction (ATR ratio), mass_index (double EMA sum), and NR7.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(vals: list[float], span: int) -> list[float]:
    if not vals:
        return []
    alpha = 2.0 / (span + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


class ChaikinVolModel(QuantModel):
    """Long-only Chaikin Volatility contraction."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        ema_days: int = 10,
        roc_days: int = 10,
        min_bars: int = 40,
        tilt: float = 0.5,
        max_cv: float = 0.0,
        scale: float = 0.15,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if ema_days < 2 or roc_days < 1:
            raise ValueError("ema_days/roc_days invalid")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._ema_days = ema_days
        self._roc_days = roc_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_cv = max_cv
        self._scale = scale

    @property
    def name(self) -> str:
        return "chaikin_vol"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._ema_days + self._roc_days + 10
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
        ranges = []
        for b in bars:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            ranges.append(max(0.0, h - l))
        ema = _ema(ranges, self._ema_days)
        if len(ema) <= self._roc_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "cv_undefined"},
            )
        prev = ema[-(self._roc_days + 1)]
        if abs(prev) < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_prev"},
            )
        cv = (ema[-1] - prev) / prev
        if cv > self._max_cv:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_cv - cv) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cv": cv,
                "hard": hard,
                "tilt": self._tilt,
                "max_cv": self._max_cv,
                "scale": self._scale,
                "ema_days": self._ema_days,
                "roc_days": self._roc_days,
            },
        )
