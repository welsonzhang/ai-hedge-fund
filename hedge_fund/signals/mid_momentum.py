"""Mid-price momentum — OHLC only (Futu-safe).

Uses lookback return of mid price (H+L)/2 instead of close-only or
typical (H+L+C)/3 momentum. Distinct from MomentumModel and TypicalMomentumModel.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class MidMomentumModel(QuantModel):
    """Long-only mid-price lookback momentum."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 60,
        min_bars: int = 40,
        tilt: float = 0.5,
        scale: float = 0.20,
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
        self._scale = scale

    @property
    def name(self) -> str:
        return "mid_momentum"

    @staticmethod
    def _mid(bar) -> float | None:
        h = float(getattr(bar, "high", bar.close) or bar.close)
        l = float(getattr(bar, "low", bar.close) or bar.close)
        if h <= 0 or l <= 0 or h < l:
            return None
        return (h + l) / 2.0

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days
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
        mids = [self._mid(b) for b in bars[-need:]]
        if any(m is None for m in mids):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        first, last = mids[0], mids[-1]
        assert first is not None and last is not None
        ret = last / first - 1.0
        hard = 0.0 if ret <= 0 else min(1.0, ret / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "mid_return": ret,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
            },
        )
