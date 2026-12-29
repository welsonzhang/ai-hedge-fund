"""Hurst exponent regime — OHLC-only (Futu-safe).

Estimate H via rescaled-range on log returns. Long when H is *below* a ceiling
(mean-reverting regime) and recent return is negative (buy the dip), distinct
from efficiency_ratio, ret_z, and mean_reversion.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log, sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _hurst_rs(returns: list[float]) -> float | None:
    n = len(returns)
    if n < 16:
        return None
    mean = sum(returns) / n
    deviations = [r - mean for r in returns]
    cum = []
    s = 0.0
    for d in deviations:
        s += d
        cum.append(s)
    r = max(cum) - min(cum)
    var = sum(d * d for d in deviations) / n
    if var < 1e-18 or r < 1e-18:
        return None
    s_dev = sqrt(var)
    # H ≈ log(R/S) / log(n)
    return log(r / s_dev) / log(n)


class HurstModel(QuantModel):
    """Long-only mean-reversion-regime + dip strength via Hurst."""

    investment_approach = "long_only"
    horizon_days = 64

    def __init__(
        self,
        *,
        lookback_days: int = 64,
        min_bars: int = 80,
        tilt: float = 0.5,
        max_hurst: float = 0.5,
        scale: float = 0.2,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 16:
            raise ValueError("lookback_days must be >= 16")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_hurst = max_hurst
        self._scale = scale

    @property
    def name(self) -> str:
        return "hurst"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        closes = [float(b.close) for b in bars]
        rets = []
        for i in range(1, len(closes)):
            if closes[i - 1] < 1e-12:
                continue
            rets.append(closes[i] / closes[i - 1] - 1.0)
        window = rets[-self._lookback_days :]
        h = _hurst_rs(window)
        if h is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "hurst_undefined"},
            )
        # mean-reverting when H < max_hurst; strength = how far below
        if h >= self._max_hurst:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_hurst - h) / self._scale)
        # require recent dip (last return negative) else zero
        if window[-1] >= 0:
            hard = 0.0
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "hurst": h,
                "last_ret": window[-1],
                "hard": hard,
                "tilt": self._tilt,
                "max_hurst": self._max_hurst,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
