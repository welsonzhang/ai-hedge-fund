"""Sortino ratio — OHLC-only (Futu-safe).

Sortino = mean(ret) / downside_dev (std of negative rets only).
Long when Sortino exceeds a floor. Distinct from residual_sharpe (idio IR),
ulcer, hv_rank, and downside_capture.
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


def _sortino(rets: list[float]) -> float | None:
    if len(rets) < 10:
        return None
    mean = sum(rets) / len(rets)
    downs = [r for r in rets if r < 0]
    if len(downs) < 3:
        # no downside — infinite-ish; treat as high
        return 10.0 if mean > 0 else None
    dvar = sum(r * r for r in downs) / len(downs)
    ddev = sqrt(dvar)
    if ddev <= 1e-18:
        return None
    return mean / ddev


class SortinoModel(QuantModel):
    """Long-only high Sortino strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_sortino: float = 0.05,
        scale: float = 0.2,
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
        self._min_sortino = min_sortino
        self._scale = scale

    @property
    def name(self) -> str:
        return "sortino"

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
        s = _sortino(rets)
        if s is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "sortino_undefined"},
            )
        if s <= self._min_sortino:
            hard = 0.0
        else:
            hard = min(1.0, (s - self._min_sortino) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "sortino": s,
                "hard": hard,
                "tilt": self._tilt,
                "min_sortino": self._min_sortino,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
