"""Tail ratio — OHLC-only (Futu-safe).

Tail ratio = 95th percentile of rets / abs(5th percentile).
Long when ratio exceeds a floor. Distinct from skew, sortino, calmar, omega.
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


def _percentile(xs: list[float], p: float) -> float:
    ys = sorted(xs)
    if not ys:
        return 0.0
    idx = int(round(p * (len(ys) - 1)))
    idx = max(0, min(len(ys) - 1, idx))
    return ys[idx]


def _tail_ratio(rets: list[float]) -> float | None:
    if len(rets) < 20:
        return None
    hi = _percentile(rets, 0.95)
    lo = _percentile(rets, 0.05)
    if abs(lo) <= 1e-18:
        return None
    return hi / abs(lo)


class TailRatioModel(QuantModel):
    """Long-only high tail-ratio strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_ratio: float = 1.0,
        scale: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 20:
            raise ValueError("lookback_days must be >= 20")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_ratio = min_ratio
        self._scale = scale

    @property
    def name(self) -> str:
        return "tail_ratio"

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
        rets = _rets(closes[-(self._lookback_days + 1) :])
        ratio = _tail_ratio(rets)
        if ratio is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ratio_undefined"},
            )
        if ratio <= self._min_ratio:
            hard = 0.0
        else:
            hard = min(1.0, (ratio - self._min_ratio) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "tail_ratio": ratio,
                "hard": hard,
                "tilt": self._tilt,
                "min_ratio": self._min_ratio,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
