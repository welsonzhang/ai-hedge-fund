"""Residual skew vs SPY — OHLC-only (Futu-safe).

Residual = stock_ret − spy_ret. Long when residual skew is positive
(right-tail idio) and residual mean > 0. Distinct from skew (raw),
residual_vol, residual_sharpe, and residual_momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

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


def _residual_skew(
    stock_closes: list[float],
    bench_closes: list[float],
    lookback: int,
) -> tuple[float, float] | None:
    if lookback < 15 or len(stock_closes) < lookback + 1 or len(bench_closes) < lookback + 1:
        return None
    s = _rets(stock_closes[-(lookback + 1) :])
    b = _rets(bench_closes[-(lookback + 1) :])
    n = min(len(s), len(b))
    if n < lookback:
        return None
    resid = [s[-n + i] - b[-n + i] for i in range(n)]
    mean = sum(resid) / n
    var = sum((r - mean) ** 2 for r in resid) / n
    if var <= 1e-18:
        return None
    std = sqrt(var)
    skew = sum(((r - mean) / std) ** 3 for r in resid) / n
    return skew, mean


class ResidualSkewModel(QuantModel):
    """Long-only positive residual-skew strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_skew: float = 0.2,
        scale: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 15:
            raise ValueError("lookback_days must be >= 15")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_skew = min_skew
        self._scale = scale

    @property
    def name(self) -> str:
        return "residual_skew"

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
        closes = [float(b.close) for b in bars]
        bcloses = [float(b.close) for b in bench]
        out = _residual_skew(closes, bcloses, self._lookback_days)
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "skew_undefined"},
            )
        skew, mean = out
        if mean <= 0 or skew <= self._min_skew:
            hard = 0.0
        else:
            hard = min(1.0, (skew - self._min_skew) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "resid_skew": skew,
                "resid_mean": mean,
                "hard": hard,
                "tilt": self._tilt,
                "min_skew": self._min_skew,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
