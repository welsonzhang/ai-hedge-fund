"""Return-sign entropy — OHLC-only (Futu-safe).

H = -p_up*log2(p_up) - p_dn*log2(p_dn) over lookback daily signs.
Long when entropy is *low* (persistent direction) and mean return > 0.
Distinct from efficiency_ratio, choppiness, hurst, and trend_r2.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log2

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _sign_entropy(rets: list[float]) -> float | None:
    if len(rets) < 10:
        return None
    up = sum(1 for r in rets if r > 0)
    dn = sum(1 for r in rets if r < 0)
    n = up + dn
    if n < 10:
        return None
    p_up = up / n
    p_dn = dn / n
    h = 0.0
    if p_up > 0:
        h -= p_up * log2(p_up)
    if p_dn > 0:
        h -= p_dn * log2(p_dn)
    return h  # in [0, 1]


class ReturnEntropyModel(QuantModel):
    """Long-only low return-sign entropy + positive mean strength."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 60,
        tilt: float = 0.5,
        max_entropy: float = 0.9,
        scale: float = 0.4,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 10:
            raise ValueError("lookback_days must be >= 10")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_entropy = max_entropy
        self._scale = scale

    @property
    def name(self) -> str:
        return "return_entropy"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 10
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need + 1):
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
            if closes[i - 1] > 0:
                rets.append(closes[i] / closes[i - 1] - 1.0)
        if len(rets) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_rets"},
            )
        window = rets[-self._lookback_days :]
        h = _sign_entropy(window)
        mean_r = sum(window) / len(window)
        if h is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "entropy_undefined"},
            )
        if mean_r <= 0 or h >= self._max_entropy:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_entropy - h) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "entropy": h,
                "mean_ret": mean_r,
                "hard": hard,
                "tilt": self._tilt,
                "max_entropy": self._max_entropy,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
