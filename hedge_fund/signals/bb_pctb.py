"""Bollinger %B recovery — OHLC-only (Futu-safe).

%B = (close − lower) / (upper − lower) with SMA±k·stdev bands. Long when %B is
*above* a floor (recovery from lower band), distinct from squeeze, keltner,
range, and residual momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _sma(vals: list[float], period: int) -> float | None:
    if len(vals) < period:
        return None
    return sum(vals[-period:]) / period


def _stdev(vals: list[float], period: int) -> float | None:
    if len(vals) < period:
        return None
    window = vals[-period:]
    mean = sum(window) / period
    var = sum((x - mean) ** 2 for x in window) / period
    return sqrt(var)


class BbPctbModel(QuantModel):
    """Long-only Bollinger %B recovery strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        num_std: float = 2.0,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_pctb: float = 0.5,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if num_std <= 0:
            raise ValueError("num_std must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._num_std = num_std
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_pctb = min_pctb
        self._scale = scale

    @property
    def name(self) -> str:
        return "bb_pctb"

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
        closes = [float(b.close) for b in bars]
        mid = _sma(closes, self._lookback_days)
        sd = _stdev(closes, self._lookback_days)
        if mid is None or sd is None or sd < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "band_undefined"},
            )
        upper = mid + self._num_std * sd
        lower = mid - self._num_std * sd
        width = upper - lower
        if width < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_width"},
            )
        pctb = (closes[-1] - lower) / width
        if pctb < self._min_pctb:
            hard = 0.0
        else:
            hard = min(1.0, (pctb - self._min_pctb) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "pctb": pctb,
                "mid": mid,
                "upper": upper,
                "lower": lower,
                "hard": hard,
                "tilt": self._tilt,
                "min_pctb": self._min_pctb,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
