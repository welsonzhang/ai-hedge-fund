"""Lag-1 return autocorrelation MR — OHLC-only (Futu-safe).

When lag-1 autocorr of returns is negative (MR regime) and the latest return
is negative, long the rebound. Distinct from hurst, ret_z, and mean_reversion.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _lag1_corr(returns: list[float]) -> float | None:
    if len(returns) < 8:
        return None
    x = returns[:-1]
    y = returns[1:]
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    dx = sqrt(sum((a - mx) ** 2 for a in x))
    dy = sqrt(sum((b - my) ** 2 for b in y))
    if dx < 1e-12 or dy < 1e-12:
        return None
    return num / (dx * dy)


class AutocorrModel(QuantModel):
    """Long-only negative-autocorr dip strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        max_corr: float = 0.0,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 8:
            raise ValueError("lookback_days must be >= 8")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_corr = max_corr
        self._scale = scale

    @property
    def name(self) -> str:
        return "autocorr"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 10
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
        corr = _lag1_corr(window)
        if corr is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "corr_undefined"},
            )
        if corr >= self._max_corr or window[-1] >= 0:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_corr - corr) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "corr": corr,
                "last_ret": window[-1],
                "hard": hard,
                "tilt": self._tilt,
                "max_corr": self._max_corr,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
