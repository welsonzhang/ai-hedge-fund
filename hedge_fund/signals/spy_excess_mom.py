"""SPY excess momentum — OHLC-only (Futu-safe).

score = stock_return - spy_return over lookback (simple excess).
Long when excess exceeds a floor. Distinct from residual_momentum (regression
resid / EWM), rs_spy, jensen_alpha, and idio_slope.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class SpyExcessMomModel(QuantModel):
    """Long-only positive excess-vs-SPY momentum strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_excess: float = 0.02,
        scale: float = 0.15,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 10:
            raise ValueError("lookback_days must be >= 10")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_excess = min_excess
        self._scale = scale

    @property
    def name(self) -> str:
        return "spy_excess_mom"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        bench = [b for b in data_client.get_prices(self._benchmark, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need) or len(bench) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        s = [float(b.close) for b in bars]
        b = [float(x.close) for x in bench]
        if len(s) < self._lookback_days + 1 or len(b) < self._lookback_days + 1:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_closes"},
            )
        s0, s1 = s[-(self._lookback_days + 1)], s[-1]
        b0, b1 = b[-(self._lookback_days + 1)], b[-1]
        if s0 <= 0 or b0 <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_prices"},
            )
        excess = (s1 / s0 - 1.0) - (b1 / b0 - 1.0)
        if excess <= self._min_excess:
            hard = 0.0
        else:
            hard = min(1.0, (excess - self._min_excess) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "excess": excess,
                "hard": hard,
                "tilt": self._tilt,
                "min_excess": self._min_excess,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
