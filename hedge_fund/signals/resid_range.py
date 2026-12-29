"""Residual range ratio — OHLC-only (Futu-safe).

Mean |OLS residual| / mean |stock return| over lookback (idio share of
move). Long when residual share is high and net residual is positive.
Distinct from residual_vol, residual_sharpe, residual_corr, and idio_slope.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ols_resid(stock: list[float], bench: list[float]) -> tuple[list[float], list[float]]:
    n = min(len(stock), len(bench))
    if n < 3:
        return [], []
    s, b = stock[-n:], bench[-n:]
    sr, br = [], []
    for i in range(1, n):
        if s[i - 1] > 0 and b[i - 1] > 0:
            sr.append(s[i] / s[i - 1] - 1.0)
            br.append(b[i] / b[i - 1] - 1.0)
    m = len(sr)
    if m < 2:
        return [], []
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return [x - mean_s for x in sr], sr
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    beta = cov / var_b
    alpha = mean_s - beta * mean_b
    return [sr[i] - (alpha + beta * br[i]) for i in range(m)], sr


class ResidRangeModel(QuantModel):
    """Long when idiosyncratic share of moves is elevated with +net resid."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 63,
        min_bars: int = 90,
        tilt: float = 0.5,
        min_share: float = 0.55,
        scale: float = 0.25,
        require_positive_net: bool = True,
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
        self._min_share = min_share
        self._scale = scale
        self._require_positive_net = require_positive_net

    @property
    def name(self) -> str:
        return "resid_range"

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
        resid, sr = _ols_resid(s[-(self._lookback_days + 1) :], b[-(self._lookback_days + 1) :])
        if len(resid) < 20 or not sr:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_resid"},
            )
        mean_abs_r = sum(abs(x) for x in resid) / len(resid)
        mean_abs_s = sum(abs(x) for x in sr) / len(sr)
        if mean_abs_s <= 1e-18:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_stock_move"},
            )
        share = mean_abs_r / mean_abs_s
        net = sum(resid)
        if self._require_positive_net and net <= 0:
            hard = 0.0
        elif share <= self._min_share:
            hard = 0.0
        else:
            hard = min(1.0, (share - self._min_share) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "share": share,
                "net": net,
                "hard": hard,
                "tilt": self._tilt,
                "min_share": self._min_share,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
