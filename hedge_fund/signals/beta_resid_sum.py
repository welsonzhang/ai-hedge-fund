"""Falling-beta residual sum — OHLC-only (Futu-safe).

Long when short-window beta is below long-window beta AND 21d residual
sum is positive. Distinct from resid_sum, volume_resid, beta_stability,
and ols_ir.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _rets(px: list[float]) -> list[float]:
    out = []
    for i in range(1, len(px)):
        if px[i - 1] > 0 and px[i] > 0:
            out.append(px[i] / px[i - 1] - 1.0)
    return out


def _beta(sr: list[float], br: list[float]) -> float | None:
    m = min(len(sr), len(br))
    if m < 5:
        return None
    sr, br = sr[-m:], br[-m:]
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return None
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    return cov / var_b


def _resid_sum(sr: list[float], br: list[float], beta: float) -> float:
    m = min(len(sr), len(br))
    return sum(sr[i] - beta * br[i] for i in range(m))


class BetaResidSumModel(QuantModel):
    """Long when beta compresses with positive residual sum."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        short_days: int = 21,
        long_days: int = 63,
        min_bars: int = 90,
        tilt: float = 0.5,
        min_sum: float = 0.015,
        max_beta_ratio: float = 0.9,
        scale: float = 0.08,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if short_days < 10 or long_days <= short_days:
            raise ValueError("need short_days < long_days and short_days >= 10")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._short_days = short_days
        self._long_days = long_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_sum = min_sum
        self._max_beta_ratio = max_beta_ratio
        self._scale = scale

    @property
    def name(self) -> str:
        return "beta_resid_sum"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._long_days + 30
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
        sr = _rets(s[-(self._long_days + 1) :])
        br = _rets(b[-(self._long_days + 1) :])
        if len(sr) < self._long_days - 5 or len(br) < self._long_days - 5:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_rets"},
            )
        beta_l = _beta(sr, br)
        beta_s = _beta(sr[-self._short_days :], br[-self._short_days :])
        if beta_l is None or beta_s is None or abs(beta_l) <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_beta"},
            )
        ratio = beta_s / beta_l if beta_l != 0 else 99.0
        rsum = _resid_sum(sr[-self._short_days :], br[-self._short_days :], beta_l)
        if rsum <= self._min_sum or ratio >= self._max_beta_ratio:
            hard = 0.0
        else:
            hard = min(1.0, (rsum - self._min_sum) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "resid_sum": rsum,
                "beta_short": beta_s,
                "beta_long": beta_l,
                "beta_ratio": ratio,
                "hard": hard,
                "tilt": self._tilt,
                "min_sum": self._min_sum,
                "max_beta_ratio": self._max_beta_ratio,
                "scale": self._scale,
                "benchmark": self._benchmark,
            },
        )
