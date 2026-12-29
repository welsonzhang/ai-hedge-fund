"""ER-adaptive momentum — OHLC-only (Futu-safe).

Kaufman ER over a fixed window picks lookback in [min_lb, max_lb];
signal is return over that adaptive lookback. Distinct from efficiency_ratio
(ER alone), momentum (fixed lb), and adaptive_cci.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _er(closes: list[float], period: int) -> float | None:
    if period < 2 or len(closes) < period + 1:
        return None
    window = closes[-(period + 1) :]
    change = abs(window[-1] - window[0])
    path = sum(abs(window[i] - window[i - 1]) for i in range(1, len(window)))
    if path <= 1e-18:
        return None
    return change / path


class AdaptiveMomModel(QuantModel):
    """Long-only adaptive-lookback momentum strength."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        er_period: int = 20,
        min_lb: int = 10,
        max_lb: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_ret: float = 0.0,
        scale: float = 0.15,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if er_period < 2 or min_lb < 2 or max_lb <= min_lb:
            raise ValueError("invalid lookback bounds")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._er_period = er_period
        self._min_lb = min_lb
        self._max_lb = max_lb
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_ret = min_ret
        self._scale = scale

    @property
    def name(self) -> str:
        return "adaptive_mom"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._max_lb + self._er_period + 20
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
        er = _er(closes, self._er_period)
        if er is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "er_undefined"},
            )
        # high ER → shorter lookback (fast trend); low ER → longer
        lb = int(round(self._max_lb - er * (self._max_lb - self._min_lb)))
        lb = max(self._min_lb, min(self._max_lb, lb))
        if len(closes) < lb + 1 or closes[-(lb + 1)] <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ret_undefined"},
            )
        ret = closes[-1] / closes[-(lb + 1)] - 1.0
        if ret <= self._min_ret:
            hard = 0.0
        else:
            hard = min(1.0, (ret - self._min_ret) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "er": er,
                "lookback": lb,
                "ret": ret,
                "hard": hard,
                "tilt": self._tilt,
                "min_ret": self._min_ret,
                "scale": self._scale,
            },
        )
