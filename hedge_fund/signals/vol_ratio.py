"""Relative volatility vs SPY — OHLC-only (Futu-safe).

Ratio = stock_vol / spy_vol. Long when ratio is *below* a ceiling and
lookback excess return (stock − SPY) is positive. Distinct from residual_vol
(idio residual std), hv_rank, atr_ratio, and beta_break.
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


def _vol(rets: list[float]) -> float | None:
    if len(rets) < 5:
        return None
    mean = sum(rets) / len(rets)
    var = sum((r - mean) ** 2 for r in rets) / len(rets)
    return sqrt(var)


class VolRatioModel(QuantModel):
    """Long-only low relative-vol + positive excess return."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 40,
        min_bars: int = 60,
        tilt: float = 0.5,
        max_ratio: float = 1.0,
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
        self._max_ratio = max_ratio
        self._scale = scale

    @property
    def name(self) -> str:
        return "vol_ratio"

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
        sv = _vol(s_rets)
        bv = _vol(b_rets)
        if sv is None or bv is None or bv <= 1e-18:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "vol_undefined"},
            )
        ratio = sv / bv
        s_base = closes[-(self._lookback_days + 1)]
        b_base = bcloses[-(self._lookback_days + 1)]
        if s_base <= 0 or b_base <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ret_undefined"},
            )
        excess = (closes[-1] / s_base - 1.0) - (bcloses[-1] / b_base - 1.0)
        if excess <= 0 or ratio > self._max_ratio:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_ratio - ratio) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vol_ratio": ratio,
                "excess": excess,
                "hard": hard,
                "tilt": self._tilt,
                "max_ratio": self._max_ratio,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
