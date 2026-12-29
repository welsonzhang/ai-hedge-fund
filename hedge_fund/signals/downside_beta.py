"""Downside beta vs SPY — OHLC-only (Futu-safe).

beta_down = Cov(r_s, r_b | r_b < 0) / Var(r_b | r_b < 0).
Long when downside beta is *below* a ceiling and lookback residual mean > 0.
Distinct from downside_capture (mean ratios), beta_break (full-sample beta),
and residual_vol / residual_sharpe.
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


def _downside_beta(stock_rets: list[float], bench_rets: list[float]) -> float | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 10:
        return None
    pairs = [(s, b) for s, b in zip(stock_rets[-n:], bench_rets[-n:]) if b < 0]
    if len(pairs) < 5:
        return None
    mean_b = sum(b for _, b in pairs) / len(pairs)
    var_b = sum((b - mean_b) ** 2 for _, b in pairs) / len(pairs)
    if var_b <= 1e-18:
        return None
    mean_s = sum(s for s, _ in pairs) / len(pairs)
    cov = sum((s - mean_s) * (b - mean_b) for s, b in pairs) / len(pairs)
    return cov / var_b


def _resid_mean(stock_rets: list[float], bench_rets: list[float]) -> float | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 10:
        return None
    resid = [stock_rets[-n + i] - bench_rets[-n + i] for i in range(n)]
    return sum(resid) / n


class DownsideBetaModel(QuantModel):
    """Long-only low downside-beta + positive residual strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        max_beta: float = 0.9,
        scale: float = 0.4,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 10:
            raise ValueError("lookback_days must be >= 10")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_beta = max_beta
        self._scale = scale

    @property
    def name(self) -> str:
        return "downside_beta"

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
        beta = _downside_beta(s_w, b_w)
        resid = _resid_mean(s_w, b_w)
        if beta is None or resid is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "beta_undefined"},
            )
        if resid <= 0 or beta >= self._max_beta:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_beta - beta) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "downside_beta": beta,
                "resid_mean": resid,
                "hard": hard,
                "tilt": self._tilt,
                "max_beta": self._max_beta,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
