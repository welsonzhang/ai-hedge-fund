"""Beta-adjusted CLV — OHLC-only (Futu-safe).

Close-location-value scaled by inverse beta vs SPY (prefer high CLV
with low beta). Distinct from closing_strength, treynor, coskew,
clv_trend, and net_pressure.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _clv(h: float, l: float, c: float) -> float:
    rng = h - l
    if rng <= 1e-12:
        return 0.0
    return (2.0 * (c - l) / rng) - 1.0


def _beta(stock: list[float], bench: list[float]) -> float:
    n = min(len(stock), len(bench))
    if n < 5:
        return 1.0
    s, b = stock[-n:], bench[-n:]
    sr, br = [], []
    for i in range(1, n):
        if s[i - 1] > 0 and b[i - 1] > 0:
            sr.append(s[i] / s[i - 1] - 1.0)
            br.append(b[i] / b[i - 1] - 1.0)
    m = len(sr)
    if m < 5:
        return 1.0
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return 1.0
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    return cov / var_b


class BetaAdjClvModel(QuantModel):
    """Long when CLV is bullish and beta is not elevated."""

    investment_approach = "long_only"
    horizon_days = 42

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        beta_lookback: int = 42,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_clv: float = 0.2,
        max_beta: float = 1.1,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if beta_lookback < 10:
            raise ValueError("beta_lookback must be >= 10")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._beta_lookback = beta_lookback
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_clv = min_clv
        self._max_beta = max_beta
        self._scale = scale

    @property
    def name(self) -> str:
        return "beta_adj_clv"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._beta_lookback + 15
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
        last = bars[-1]
        clv = _clv(float(last.high), float(last.low), float(last.close))
        s = [float(b.close) for b in bars]
        b = [float(x.close) for x in bench]
        beta = _beta(s[-(self._beta_lookback + 1) :], b[-(self._beta_lookback + 1) :])
        if clv < self._min_clv or beta > self._max_beta:
            hard = 0.0
        else:
            clv_part = min(1.0, (clv - self._min_clv) / (1.0 - self._min_clv + 1e-9))
            beta_part = min(1.0, (self._max_beta - beta) / max(self._max_beta, 1e-9))
            hard = min(1.0, 0.55 * clv_part + 0.45 * beta_part)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "clv": clv,
                "beta": beta,
                "hard": hard,
                "tilt": self._tilt,
                "min_clv": self._min_clv,
                "max_beta": self._max_beta,
                "scale": self._scale,
                "beta_lookback": self._beta_lookback,
                "benchmark": self._benchmark,
            },
        )
