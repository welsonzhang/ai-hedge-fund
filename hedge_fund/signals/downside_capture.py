"""Downside capture vs SPY — OHLC-only (Futu-safe).

Capture_down = mean(stock ret | SPY down) / mean(SPY ret | SPY down).
Long when capture is *below* a ceiling (defensive) and lookback return > 0.
Distinct from upside_capture, beta_break, residual_vol, and residual_sharpe.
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


def _downside_capture(stock_rets: list[float], bench_rets: list[float]) -> float | None:
    n = min(len(stock_rets), len(bench_rets))
    if n < 10:
        return None
    s = stock_rets[-n:]
    b = bench_rets[-n:]
    dn_s = [x for x, y in zip(s, b) if y < 0]
    dn_b = [y for y in b if y < 0]
    if len(dn_b) < 5:
        return None
    mean_b = sum(dn_b) / len(dn_b)  # negative
    if abs(mean_b) <= 1e-18:
        return None
    mean_s = sum(dn_s) / len(dn_s)
    return mean_s / mean_b  # >1 = worse than market on down days


class DownsideCaptureModel(QuantModel):
    """Long-only low downside-capture + positive return strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        max_capture: float = 0.9,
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
        self._max_capture = max_capture
        self._scale = scale

    @property
    def name(self) -> str:
        return "downside_capture"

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
        cap = _downside_capture(s_rets, b_rets)
        if cap is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "capture_undefined"},
            )
        base = closes[-(self._lookback_days + 1)]
        stock_ret = closes[-1] / base - 1.0 if base > 0 else 0.0
        if stock_ret <= 0 or cap > self._max_capture:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_capture - cap) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "downside_capture": cap,
                "stock_ret": stock_ret,
                "hard": hard,
                "tilt": self._tilt,
                "max_capture": self._max_capture,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
