"""Residual acceleration vs SPY — OHLC-only (Futu-safe).

accel = mean(resid_recent) - mean(resid_prior) over equal halves.
Long when accel exceeds a floor and recent resid mean > 0.
Distinct from residual_momentum, return_accel, idio_slope, and residual_sharpe.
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


def _resid_accel(stock_rets: list[float], bench_rets: list[float]) -> tuple[float, float] | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 20:
        return None
    resid = [stock_rets[-n + i] - bench_rets[-n + i] for i in range(n)]
    mid = n // 2
    prior = resid[:mid]
    recent = resid[mid:]
    if not prior or not recent:
        return None
    mean_p = sum(prior) / len(prior)
    mean_r = sum(recent) / len(recent)
    return mean_r - mean_p, mean_r


class ResidualAccelModel(QuantModel):
    """Long-only accelerating residual + positive recent resid strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_accel: float = 0.0002,
        scale: float = 0.001,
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
        self._min_accel = min_accel
        self._scale = scale

    @property
    def name(self) -> str:
        return "residual_accel"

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
        pair = _resid_accel(
            s_rets[-self._lookback_days :], b_rets[-self._lookback_days :]
        )
        if pair is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "accel_undefined"},
            )
        accel, recent = pair
        if accel <= self._min_accel or recent <= 0:
            hard = 0.0
        else:
            hard = min(1.0, (accel - self._min_accel) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "resid_accel": accel,
                "resid_recent": recent,
                "hard": hard,
                "tilt": self._tilt,
                "min_accel": self._min_accel,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
