"""Idiosyncratic residual slope — OHLC-only vs SPY (Futu-safe).

OLS slope of cumulative residual return vs time index. Long when slope exceeds
a floor. Distinct from residual_momentum (mean), residual_sharpe (IR),
jensen_alpha (intercept), and trend_r2 (price R²).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _rets(closes: list[float]) -> list[float]:
    out = []
    for i in range(1, len(closes)):
        if closes[i - 1] > 0:
            out.append(closes[i] / closes[i - 1] - 1.0)
        else:
            out.append(0.0)
    return out


def _idio_slope(stock_rets: list[float], bench_rets: list[float]) -> float | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 10:
        return None
    resid = [stock_rets[-n + i] - bench_rets[-n + i] for i in range(n)]
    cum = []
    s = 0.0
    for r in resid:
        s += r
        cum.append(s)
    # OLS slope of cum vs i=0..n-1
    mean_x = (n - 1) / 2.0
    mean_y = sum(cum) / n
    var_x = sum((i - mean_x) ** 2 for i in range(n))
    if var_x <= 1e-18:
        return None
    cov = sum((i - mean_x) * (cum[i] - mean_y) for i in range(n))
    return cov / var_x


class IdioSlopeModel(QuantModel):
    """Long-only positive idiosyncratic residual-slope strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_slope: float = 0.0002,
        scale: float = 0.001,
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
        self._min_slope = min_slope
        self._scale = scale

    @property
    def name(self) -> str:
        return "idio_slope"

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
        s_rets = _rets([float(b.close) for b in bars])
        b_rets = _rets([float(b.close) for b in bench])
        if len(s_rets) < self._lookback_days or len(b_rets) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_rets"},
            )
        slope = _idio_slope(
            s_rets[-self._lookback_days :], b_rets[-self._lookback_days :]
        )
        if slope is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "slope_undefined"},
            )
        if slope <= self._min_slope:
            hard = 0.0
        else:
            hard = min(1.0, (slope - self._min_slope) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "idio_slope": slope,
                "hard": hard,
                "tilt": self._tilt,
                "min_slope": self._min_slope,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
