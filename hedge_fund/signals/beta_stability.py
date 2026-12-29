"""Beta stability vs SPY — OHLC-only (Futu-safe).

Split lookback into two halves; score = 1 - |beta1 - beta2| / (|beta1|+|beta2|+eps).
Long when beta is stable and residual mean > 0.
Distinct from beta_break, treynor, correlation_break, and residual_sharpe.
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


def _beta(stock_rets: list[float], bench_rets: list[float]) -> float | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 10:
        return None
    s = stock_rets[-n:]
    b = bench_rets[-n:]
    mean_s = sum(s) / n
    mean_b = sum(b) / n
    var_b = sum((x - mean_b) ** 2 for x in b) / n
    if var_b <= 1e-18:
        return None
    cov = sum((s[i] - mean_s) * (b[i] - mean_b) for i in range(n)) / n
    return cov / var_b


def _resid_mean(stock_rets: list[float], bench_rets: list[float]) -> float | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 10:
        return None
    resid = [stock_rets[-n + i] - bench_rets[-n + i] for i in range(n)]
    return sum(resid) / n


class BetaStabilityModel(QuantModel):
    """Long-only stable-beta + positive residual strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_stability: float = 0.7,
        scale: float = 0.3,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 20:
            raise ValueError("lookback_days must be >= 20")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_stability = min_stability
        self._scale = scale

    @property
    def name(self) -> str:
        return "beta_stability"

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
        s_w = s_rets[-self._lookback_days :]
        b_w = b_rets[-self._lookback_days :]
        mid = len(s_w) // 2
        b1 = _beta(s_w[:mid], b_w[:mid])
        b2 = _beta(s_w[mid:], b_w[mid:])
        resid = _resid_mean(s_w, b_w)
        if b1 is None or b2 is None or resid is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "beta_undefined"},
            )
        denom = abs(b1) + abs(b2) + 1e-9
        stability = 1.0 - abs(b1 - b2) / denom
        if resid <= 0 or stability <= self._min_stability:
            hard = 0.0
        else:
            hard = min(1.0, (stability - self._min_stability) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "beta1": b1,
                "beta2": b2,
                "stability": stability,
                "resid_mean": resid,
                "hard": hard,
                "tilt": self._tilt,
                "min_stability": self._min_stability,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
