"""Slow residual EWM — OHLC-only (Futu-safe).

EWM mean of beta residuals with half-life 21 (vs resid_ewm hl=10, resid_ewm5
hl=5). Distinct from resid_ewm, resid_ewm5, resid_sum, and resid_median.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import exp, log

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


def _ewm_mean(xs: list[float], halflife: float) -> float:
    if not xs:
        return 0.0
    alpha = 1.0 - exp(log(0.5) / max(halflife, 1e-9))
    m = xs[0]
    for x in xs[1:]:
        m = alpha * x + (1.0 - alpha) * m
    return m


class ResidEwm21Model(QuantModel):
    """Long when slow EWM mean of beta residuals exceeds a floor."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 84,
        halflife: float = 21.0,
        min_bars: int = 100,
        tilt: float = 0.5,
        min_ewm: float = 0.0008,
        scale: float = 0.003,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 30:
            raise ValueError("lookback_days must be >= 30")
        if halflife <= 0:
            raise ValueError("halflife must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._halflife = halflife
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_ewm = min_ewm
        self._scale = scale

    @property
    def name(self) -> str:
        return "resid_ewm21"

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
        resid = _beta_resid(s[-(self._lookback_days + 1) :], b[-(self._lookback_days + 1) :])
        if len(resid) < 20:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_resid"},
            )
        ewm = _ewm_mean(resid, self._halflife)
        if ewm <= self._min_ewm:
            hard = 0.0
        else:
            hard = min(1.0, (ewm - self._min_ewm) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ewm": ewm,
                "hard": hard,
                "tilt": self._tilt,
                "min_ewm": self._min_ewm,
                "scale": self._scale,
                "halflife": self._halflife,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
