"""Residual autocorrelation — OHLC-only vs SPY (Futu-safe).

Lag-1 autocorr of residual returns. Prefer *negative* resid autocorr (mean
reverting idio noise) with positive resid mean. Distinct from autocorr (price),
residual_momentum, residual_vol, and idio_slope.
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


def _resid_ac1(stock_rets: list[float], bench_rets: list[float]) -> tuple[float, float] | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 20:
        return None
    resid = [stock_rets[-n + i] - bench_rets[-n + i] for i in range(n)]
    mean = sum(resid) / n
    x = resid[:-1]
    y = resid[1:]
    mx = sum(x) / len(x)
    my = sum(y) / len(y)
    vx = sum((a - mx) ** 2 for a in x) / len(x)
    vy = sum((b - my) ** 2 for b in y) / len(y)
    if vx <= 1e-18 or vy <= 1e-18:
        return None
    cov = sum((x[i] - mx) * (y[i] - my) for i in range(len(x))) / len(x)
    ac1 = cov / (sqrt(vx) * sqrt(vy))
    return ac1, mean


class ResidualCorrModel(QuantModel):
    """Long-only negative residual autocorr + positive resid mean."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        max_ac1: float = -0.05,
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
        self._max_ac1 = max_ac1
        self._scale = scale

    @property
    def name(self) -> str:
        return "residual_corr"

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
        pair = _resid_ac1(
            s_rets[-self._lookback_days :], b_rets[-self._lookback_days :]
        )
        if pair is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ac1_undefined"},
            )
        ac1, mean = pair
        if mean <= 0 or ac1 >= self._max_ac1:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_ac1 - ac1) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "resid_ac1": ac1,
                "resid_mean": mean,
                "hard": hard,
                "tilt": self._tilt,
                "max_ac1": self._max_ac1,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
