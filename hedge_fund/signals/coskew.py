"""Coskewness vs SPY — OHLC-only (Futu-safe).

coskew = E[(r_s-μ_s)(r_b-μ_b)^2] / (σ_s σ_b^2).
Prefer *negative* coskew (crash-resistant) with positive residual mean.
Distinct from residual_skew (idio skew), downside_capture, and treynor.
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


def _coskew(stock_rets: list[float], bench_rets: list[float]) -> float | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 20:
        return None
    s = stock_rets[-n:]
    b = bench_rets[-n:]
    mean_s = sum(s) / n
    mean_b = sum(b) / n
    var_s = sum((x - mean_s) ** 2 for x in s) / n
    var_b = sum((x - mean_b) ** 2 for x in b) / n
    if var_s <= 1e-18 or var_b <= 1e-18:
        return None
    sig_s = sqrt(var_s)
    sig_b = sqrt(var_b)
    mom = sum((s[i] - mean_s) * (b[i] - mean_b) ** 2 for i in range(n)) / n
    return mom / (sig_s * var_b)


def _resid_mean(stock_rets: list[float], bench_rets: list[float]) -> float | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 10:
        return None
    resid = [stock_rets[-n + i] - bench_rets[-n + i] for i in range(n)]
    return sum(resid) / n


class CoskewModel(QuantModel):
    """Long-only low (negative) coskew + positive residual strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        max_coskew: float = 0.0,
        scale: float = 0.5,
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
        self._max_coskew = max_coskew
        self._scale = scale

    @property
    def name(self) -> str:
        return "coskew"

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
        s_w = s_rets[-self._lookback_days :]
        b_w = b_rets[-self._lookback_days :]
        ck = _coskew(s_w, b_w)
        resid = _resid_mean(s_w, b_w)
        if ck is None or resid is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "coskew_undefined"},
            )
        if resid <= 0 or ck >= self._max_coskew:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_coskew - ck) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "coskew": ck,
                "resid_mean": resid,
                "hard": hard,
                "tilt": self._tilt,
                "max_coskew": self._max_coskew,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
