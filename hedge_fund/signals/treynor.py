"""Treynor ratio vs SPY — OHLC-only (Futu-safe).

Treynor ≈ mean(stock - bench) / beta_full. Long when Treynor exceeds a floor
and beta > 0. Distinct from residual_sharpe (IR uses resid vol), jensen_alpha
(raw alpha), and downside_beta (conditional beta).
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


def _beta_and_excess(
    stock_rets: list[float], bench_rets: list[float]
) -> tuple[float, float] | None:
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
    beta = cov / var_b
    excess = mean_s - mean_b
    return beta, excess


class TreynorModel(QuantModel):
    """Long-only high Treynor (excess / beta) strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_treynor: float = 0.0005,
        scale: float = 0.002,
        min_beta: float = 0.15,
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
        self._min_treynor = min_treynor
        self._scale = scale
        self._min_beta = min_beta

    @property
    def name(self) -> str:
        return "treynor"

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
        pair = _beta_and_excess(
            s_rets[-self._lookback_days :], b_rets[-self._lookback_days :]
        )
        if pair is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "beta_undefined"},
            )
        beta, excess = pair
        if beta < self._min_beta:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "beta_too_low", "beta": beta},
            )
        treynor = excess / beta
        if treynor <= self._min_treynor:
            hard = 0.0
        else:
            hard = min(1.0, (treynor - self._min_treynor) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "treynor": treynor,
                "beta": beta,
                "excess": excess,
                "hard": hard,
                "tilt": self._tilt,
                "min_treynor": self._min_treynor,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
