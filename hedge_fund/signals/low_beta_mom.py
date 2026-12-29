"""Low-beta momentum — OHLC-only (Futu-safe).

Long when trailing return is strong AND OLS beta vs SPY is below a ceiling.
Distinct from residual_momentum, beta_resid_sum, treynor, and ols_ir.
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
    if m < 8:
        return None
    sr, br = sr[-m:], br[-m:]
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return None
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    return cov / var_b


class LowBetaMomModel(QuantModel):
    """Long when momentum is elevated with subdued market beta."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        mom_days: int = 63,
        beta_days: int = 63,
        min_bars: int = 90,
        tilt: float = 0.5,
        min_mom: float = 0.08,
        max_beta: float = 0.85,
        scale: float = 0.25,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if mom_days < 20 or beta_days < 20:
            raise ValueError("mom_days and beta_days must be >= 20")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._mom_days = mom_days
        self._beta_days = beta_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_mom = min_mom
        self._max_beta = max_beta
        self._scale = scale

    @property
    def name(self) -> str:
        return "low_beta_mom"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._mom_days, self._beta_days) + 30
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
        if s[-(self._mom_days + 1)] <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        mom = s[-1] / s[-(self._mom_days + 1)] - 1.0
        sr = _rets(s[-(self._beta_days + 1) :])
        br = _rets(b[-(self._beta_days + 1) :])
        beta = _beta(sr, br)
        if beta is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_beta"},
            )
        if mom <= self._min_mom or beta > self._max_beta:
            hard = 0.0
        else:
            hard = min(1.0, (mom - self._min_mom) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "mom": mom,
                "beta": beta,
                "hard": hard,
                "tilt": self._tilt,
                "min_mom": self._min_mom,
                "max_beta": self._max_beta,
                "scale": self._scale,
                "mom_days": self._mom_days,
                "beta_days": self._beta_days,
                "benchmark": self._benchmark,
            },
        )
