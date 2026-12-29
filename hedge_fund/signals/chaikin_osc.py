"""Chaikin Oscillator — OHLC+volume only (Futu-safe).

ADL accumulates CLV×volume; oscillator = EMA_fast(ADL) − EMA_slow(ADL).
Long when oscillator is *below* a ceiling (money-flow washout), distinct
from CMF (normalized CLV sum) and OBV (signed-volume path).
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


class ChaikinOscModel(QuantModel):
    """Long-only Chaikin Oscillator oversold strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        fast_days: int = 3,
        slow_days: int = 10,
        min_bars: int = 30,
        tilt: float = 0.5,
        max_osc: float = 0.0,
        scale: float = 1.0,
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
        self._max_osc = max_osc
        self._scale = scale

    @property
    def name(self) -> str:
        return "chaikin_osc"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow_days + 10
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
        adl = 0.0
        series: list[float] = []
        for b in bars:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            vol = float(getattr(b, "volume", 0) or 0)
            if h <= 0 or l <= 0 or c <= 0 or vol < 0:
                series.append(adl)
                continue
            span = h - l
            clv = 0.0 if span <= 1e-12 else ((c - l) - (h - c)) / span
            adl += clv * vol
            series.append(adl)
        # Normalize by last |ADL| scale so osc is dimensionless-ish.
        denom = max(abs(series[-1]), 1.0)
        norm = [x / denom for x in series]
        fast = _ema(norm, self._fast_days)[-1]
        slow = _ema(norm, self._slow_days)[-1]
        osc = fast - slow
        if osc > self._max_osc:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_osc - osc) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "osc": osc,
                "hard": hard,
                "tilt": self._tilt,
                "max_osc": self._max_osc,
                "scale": self._scale,
                "fast_days": self._fast_days,
                "slow_days": self._slow_days,
            },
        )
