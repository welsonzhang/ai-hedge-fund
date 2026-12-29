"""Higuchi fractal dimension — OHLC-only (Futu-safe).

Low fractal dimension ≈ smoother / more trending path. Long when FD is
*below* a ceiling and close is above its SMA. Distinct from frama
(adaptive MA), hurst (R/S), and efficiency_ratio.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _higuchi_fd(closes: list[float], k_max: int = 8) -> float | None:
    n = len(closes)
    if n < k_max * 4 or k_max < 2:
        return None
    lk = []
    ks = []
    for k in range(1, k_max + 1):
        lengths = []
        for m in range(k):
            idx = list(range(m, n, k))
            if len(idx) < 2:
                continue
            length = sum(abs(closes[idx[i]] - closes[idx[i - 1]]) for i in range(1, len(idx)))
            length *= (n - 1) / (k * (len(idx) - 1) * k)
            lengths.append(length)
        if not lengths:
            continue
        lk.append(sum(lengths) / len(lengths))
        ks.append(k)
    if len(lk) < 3:
        return None
    # FD ≈ −slope of log(L(k)) vs log(k)
    log_k = [log(k) for k in ks]
    log_l = [log(l) if l > 0 else 0.0 for l in lk]
    mean_x = sum(log_k) / len(log_k)
    mean_y = sum(log_l) / len(log_l)
    var_x = sum((x - mean_x) ** 2 for x in log_k)
    if var_x <= 0:
        return None
    cov = sum((x - mean_x) * (y - mean_y) for x, y in zip(log_k, log_l))
    slope = cov / var_x
    return -slope


class FractalDimModel(QuantModel):
    """Long-only low fractal-dimension (trend) strength."""

    investment_approach = "long_only"
    horizon_days = 50

    def __init__(
        self,
        *,
        lookback_days: int = 50,
        k_max: int = 8,
        sma_days: int = 20,
        min_bars: int = 80,
        tilt: float = 0.5,
        max_fd: float = 1.6,
        scale: float = 0.4,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 20 or k_max < 2:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._k_max = k_max
        self._sma_days = sma_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_fd = max_fd
        self._scale = scale

    @property
    def name(self) -> str:
        return "fractal_dim"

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
        fd = _higuchi_fd(closes[-self._lookback_days :], self._k_max)
        if fd is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "fd_undefined"},
            )
        sma = sum(closes[-self._sma_days :]) / self._sma_days
        above = closes[-1] > sma
        # Lower FD is better; score distance below max_fd
        if not above or fd > self._max_fd:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_fd - fd) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "fd": fd,
                "above_sma": above,
                "hard": hard,
                "tilt": self._tilt,
                "max_fd": self._max_fd,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
