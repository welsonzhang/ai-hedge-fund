"""Upside capture vs SPY — OHLC-only (Futu-safe).

Capture = mean(stock ret | SPY up) / mean(SPY ret | SPY up).
Long when capture exceeds a floor. Distinct from residual_momentum,
rs_spy, residual_sharpe, and beta_break.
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


def _upside_capture(stock_rets: list[float], bench_rets: list[float]) -> float | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 10:
        return None
    s = stock_rets[-n:]
    b = bench_rets[-n:]
    up_s = [x for x, y in zip(s, b) if y > 0]
    up_b = [y for y in b if y > 0]
    if len(up_b) < 5:
        return None
    mean_b = sum(up_b) / len(up_b)
    if mean_b <= 1e-18:
        return None
    mean_s = sum(up_s) / len(up_s)
    return mean_s / mean_b


class UpsideCaptureModel(QuantModel):
    """Long-only high upside-capture strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_capture: float = 1.0,
        scale: float = 0.5,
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
        self._min_capture = min_capture
        self._scale = scale

    @property
    def name(self) -> str:
        return "upside_capture"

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
        s_rets = _rets(closes[-(self._lookback_days + 1) :])
        b_rets = _rets(bcloses[-(self._lookback_days + 1) :])
        cap = _upside_capture(s_rets, b_rets)
        if cap is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "capture_undefined"},
            )
        if cap <= self._min_capture:
            hard = 0.0
        else:
            hard = min(1.0, (cap - self._min_capture) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "upside_capture": cap,
                "hard": hard,
                "tilt": self._tilt,
                "min_capture": self._min_capture,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
