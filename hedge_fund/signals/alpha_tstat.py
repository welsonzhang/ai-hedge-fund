"""Alpha t-stat — OHLC-only (Futu-safe).

OLS alpha vs SPY divided by its standard error (t-statistic).
Distinct from jensen_alpha (raw alpha), residual_sharpe, treynor,
idio_slope, and residual_momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _aligned_rets(stock: list[float], bench: list[float]) -> tuple[list[float], list[float]]:
    n = min(len(stock), len(bench))
    s, b = stock[-n:], bench[-n:]
    sr, br = [], []
    for i in range(1, n):
        if s[i - 1] > 0 and b[i - 1] > 0:
            sr.append(s[i] / s[i - 1] - 1.0)
            br.append(b[i] / b[i - 1] - 1.0)
    return sr, br


def _alpha_tstat(sr: list[float], br: list[float]) -> tuple[float, float, float]:
    m = len(sr)
    if m < 10:
        return 0.0, 0.0, 0.0
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return 0.0, 0.0, 0.0
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    beta = cov / var_b
    alpha = mean_s - beta * mean_b
    resid = [sr[i] - (alpha + beta * br[i]) for i in range(m)]
    sse = sum(r * r for r in resid)
    # Var(alpha) ≈ sigma^2 * (1/n + mean_b^2 / Sxx)
    sigma2 = sse / max(m - 2, 1)
    sxx = var_b  # already sum (b - mean)^2
    var_alpha = sigma2 * (1.0 / m + (mean_b * mean_b) / sxx)
    if var_alpha <= 1e-18:
        return alpha, beta, 0.0
    tstat = alpha / sqrt(var_alpha)
    return alpha, beta, tstat


class AlphaTstatModel(QuantModel):
    """Long when OLS alpha t-stat exceeds a positive floor."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 63,
        min_bars: int = 90,
        tilt: float = 0.5,
        min_tstat: float = 0.5,
        scale: float = 1.5,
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
        self._min_tstat = min_tstat
        self._scale = scale

    @property
    def name(self) -> str:
        return "alpha_tstat"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 30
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
        sr, br = _aligned_rets(s[-(self._lookback_days + 1) :], b[-(self._lookback_days + 1) :])
        if len(sr) < 20:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_rets"},
            )
        alpha, beta, tstat = _alpha_tstat(sr, br)
        if tstat <= self._min_tstat:
            hard = 0.0
        else:
            hard = min(1.0, (tstat - self._min_tstat) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "alpha": alpha,
                "beta": beta,
                "tstat": tstat,
                "hard": hard,
                "tilt": self._tilt,
                "min_tstat": self._min_tstat,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
