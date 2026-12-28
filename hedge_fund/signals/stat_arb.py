"""Cross-sectional residual mean-reversion vs a benchmark — prices only.

Classic single-factor residual: overweight names that lagged the benchmark
over the lookback (expect reversion of the residual), blended with an
equal-weight floor so the book stays invested in a bull market.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel

_STAT_ARB_TILT = 0.5


class StatArbModel(QuantModel):
    """Long-only residual mean-reversion vs a benchmark (default SPY).

    Uses only ``get_prices`` so it runs against Futu OpenD without FD keys.
    Distinct from absolute ``mean_reversion`` (no market hedge) and from
    ``momentum`` (same-direction absolute winners).
    """

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 20,
        min_bars: int = 15,
        tilt: float = _STAT_ARB_TILT,
        scale: float = 0.10,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._bench_cache: dict[str, float | None] = {}

    @property
    def name(self) -> str:
        return "stat_arb"

    def _benchmark_return(self, date: str, data_client: DataClient) -> float | None:
        if date in self._bench_cache:
            return self._bench_cache[date]
        start = (date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 3)).isoformat()
        bars = [b for b in data_client.get_prices(self._benchmark, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            self._bench_cache[date] = None
            return None
        window = bars[-self._lookback_days :]
        first, last = window[0].close, window[-1].close
        if first <= 0 or last <= 0:
            self._bench_cache[date] = None
            return None
        ret = last / first - 1.0
        self._bench_cache[date] = ret
        return ret

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        bench_ret = self._benchmark_return(date, data_client)
        if bench_ret is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "benchmark_insufficient"},
            )
        start = (date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        window = bars[-self._lookback_days :]
        first, last = window[0].close, window[-1].close
        if first <= 0 or last <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        ticker_ret = last / first - 1.0
        residual = ticker_ret - bench_ret
        # Hard residual-reversion in [0, 1]: only laggards vs SPY get the active sleeve.
        hard = 0.0 if residual >= 0.0 else min(1.0, (-residual) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ticker_return": ticker_ret,
                "benchmark_return": bench_ret,
                "residual": residual,
                "hard": hard,
                "tilt": self._tilt,
                "bars": len(window),
            },
        )
