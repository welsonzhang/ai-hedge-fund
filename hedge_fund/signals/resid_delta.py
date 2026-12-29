"""Residual sum acceleration — OHLC-only (Futu-safe).

Delta of consecutive short-window beta residual sums (recent − prior).
Distinct from residual_accel, resid_sum, resid_slope, and resid_ewm.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _beta_resid(stock: list[float], bench: list[float]) -> list[float]:
    n = min(len(stock), len(bench))
    if n < 3:
        return []
    s, b = stock[-n:], bench[-n:]
    sr, br = [], []
    for i in range(1, n):
        if s[i - 1] > 0 and b[i - 1] > 0:
            sr.append(s[i] / s[i - 1] - 1.0)
            br.append(b[i] / b[i - 1] - 1.0)
    m = len(sr)
    if m < 2:
        return []
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return list(sr)
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    beta = cov / var_b
    return [sr[i] - beta * br[i] for i in range(m)]


class ResidDeltaModel(QuantModel):
    """Long when recent residual-sum exceeds prior window sum."""

    investment_approach = "long_only"
    horizon_days = 21

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        window: int = 10,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_delta: float = 0.01,
        scale: float = 0.06,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if window < 5:
            raise ValueError("window must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._window = window
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_delta = min_delta
        self._scale = scale

    @property
    def name(self) -> str:
        return "resid_delta"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._window * 2 + 30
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
        resid = _beta_resid(s[-(self._window * 2 + 5) :], b[-(self._window * 2 + 5) :])
        if len(resid) < self._window * 2:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_resid"},
            )
        recent = sum(resid[-self._window :])
        prior = sum(resid[-2 * self._window : -self._window])
        delta = recent - prior
        if delta <= self._min_delta:
            hard = 0.0
        else:
            hard = min(1.0, (delta - self._min_delta) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "delta": delta,
                "recent": recent,
                "prior": prior,
                "hard": hard,
                "tilt": self._tilt,
                "min_delta": self._min_delta,
                "scale": self._scale,
                "window": self._window,
                "benchmark": self._benchmark,
            },
        )
