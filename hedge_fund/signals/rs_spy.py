"""Relative strength vs SPY — OHLC-only (Futu-safe).

RS = cumulative return(ticker) / cumulative return(SPY) over lookback.
Long when RS − 1 is *above* a floor, distinct from residual_momentum
(which uses beta-hedged residual) and plain momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class RsSpyModel(QuantModel):
    """Long-only relative-strength-vs-SPY strength."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        lookback_days: int = 63,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_rs: float = 0.0,
        scale: float = 0.15,
        benchmark: str = "SPY",
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_rs = min_rs
        self._scale = scale
        self._benchmark = benchmark

    @property
    def name(self) -> str:
        return "rs_spy"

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
        # align by date
        bmap = {b.time[:10]: float(b.close) for b in bench}
        paired = []
        for b in bars:
            d = b.time[:10]
            if d in bmap:
                paired.append((float(b.close), bmap[d]))
        if len(paired) < self._lookback_days + 1:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "align_fail"},
            )
        t0, s0 = paired[-1 - self._lookback_days]
        t1, s1 = paired[-1]
        if t0 < 1e-12 or s0 < 1e-12 or s1 < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_prices"},
            )
        rs = (t1 / t0) / (s1 / s0) - 1.0
        if rs < self._min_rs:
            hard = 0.0
        else:
            hard = min(1.0, (rs - self._min_rs) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "rs": rs,
                "hard": hard,
                "tilt": self._tilt,
                "min_rs": self._min_rs,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
