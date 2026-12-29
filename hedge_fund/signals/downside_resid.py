"""Downside residual — OHLC-only (Futu-safe).

Mean beta-only residual vs SPY on days when SPY return < 0.
Distinct from downside_capture, upside_resid, residual_accel, coskew,
and ols_ir.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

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


def _beta(sr: list[float], br: list[float]) -> float:
    m = len(sr)
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return 1.0
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    return cov / var_b


class DownsideResidModel(QuantModel):
    """Long when downside-day residual mean is positive and strong."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 63,
        min_bars: int = 90,
        min_down_days: int = 12,
        tilt: float = 0.5,
        min_mean: float = 0.0003,
        scale: float = 0.003,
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
        self._min_down_days = min_down_days
        self._tilt = tilt
        self._min_mean = min_mean
        self._scale = scale

    @property
    def name(self) -> str:
        return "downside_resid"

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
        if len(sr) < self._min_down_days + 5:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_rets"},
            )
        beta = _beta(sr, br)
        down = [sr[i] - beta * br[i] for i in range(len(sr)) if br[i] < 0]
        if len(down) < self._min_down_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "few_down_days", "n_down": len(down)},
            )
        mean_d = sum(down) / len(down)
        if mean_d <= self._min_mean:
            hard = 0.0
        else:
            hard = min(1.0, (mean_d - self._min_mean) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "mean_down": mean_d,
                "n_down": len(down),
                "beta": beta,
                "hard": hard,
                "tilt": self._tilt,
                "min_mean": self._min_mean,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
