"""Idiosyncratic Sortino vs SPY — OHLC-only (Futu-safe).

Residual = stock_ret − spy_ret. Score = mean(resid) / downside_dev(resid).
Long when score exceeds a floor. Distinct from residual_sharpe (full resid vol),
residual_vol (low vol gate), sortino (raw), and downside_capture.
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


def _idio_sortino(stock_closes: list[float], bench_closes: list[float], lookback: int) -> float | None:
    if lookback < 10 or len(stock_closes) < lookback + 1 or len(bench_closes) < lookback + 1:
        return None
    s = _rets(stock_closes[-(lookback + 1) :])
    b = _rets(bench_closes[-(lookback + 1) :])
    n = min(len(s), len(b))
    if n < lookback:
        return None
    resid = [s[-n + i] - b[-n + i] for i in range(n)]
    mean = sum(resid) / n
    downs = [r for r in resid if r < 0]
    if len(downs) < 3:
        return 10.0 if mean > 0 else None
    ddev = sqrt(sum(r * r for r in downs) / len(downs))
    if ddev <= 1e-18:
        return None
    return mean / ddev


class IdioSortinoModel(QuantModel):
    """Long-only high idiosyncratic Sortino strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_score: float = 0.05,
        scale: float = 0.2,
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
        self._min_score = min_score
        self._scale = scale

    @property
    def name(self) -> str:
        return "idio_sortino"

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
        closes = [float(b.close) for b in bars]
        bcloses = [float(b.close) for b in bench]
        score = _idio_sortino(closes, bcloses, self._lookback_days)
        if score is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "score_undefined"},
            )
        if score <= self._min_score:
            hard = 0.0
        else:
            hard = min(1.0, (score - self._min_score) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "idio_sortino": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_score": self._min_score,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
