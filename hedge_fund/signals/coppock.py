"""Coppock Curve — OHLC only (Futu-safe).

Coppock = WMA of (ROC_long + ROC_short). Long when the curve is *above*
a floor (classic long-term buy thrust), distinct from raw roc and TRIX
(triple-smoothed EMA ROC).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _wma(values: list[float], span: int) -> float:
    window = values[-span:]
    weights = list(range(1, len(window) + 1))
    return sum(v * w for v, w in zip(window, weights)) / sum(weights)


class CoppockModel(QuantModel):
    """Long-only Coppock Curve strength."""

    investment_approach = "long_only"
    horizon_days = 63

    def __init__(
        self,
        *,
        roc_long: int = 14,
        roc_short: int = 11,
        wma_days: int = 10,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_coppock: float = 0.0,
        scale: float = 0.05,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if roc_short < 2 or roc_long <= roc_short or wma_days < 2:
            raise ValueError("need 2 <= roc_short < roc_long and wma_days >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._roc_long = roc_long
        self._roc_short = roc_short
        self._wma_days = wma_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_coppock = min_coppock
        self._scale = scale

    @property
    def name(self) -> str:
        return "coppock"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._roc_long + self._wma_days + 5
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
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        sums: list[float] = []
        for i in range(self._roc_long, len(closes)):
            base_l = closes[i - self._roc_long]
            base_s = closes[i - self._roc_short]
            if base_l <= 1e-12 or base_s <= 1e-12:
                continue
            sums.append(closes[i] / base_l - 1.0 + closes[i] / base_s - 1.0)
        if len(sums) < self._wma_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_sums"},
            )
        curve = _wma(sums, self._wma_days)
        if curve < self._min_coppock:
            hard = 0.0
        else:
            hard = min(1.0, (curve - self._min_coppock) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "coppock": curve,
                "hard": hard,
                "tilt": self._tilt,
                "min_coppock": self._min_coppock,
                "scale": self._scale,
                "roc_long": self._roc_long,
                "roc_short": self._roc_short,
                "wma_days": self._wma_days,
            },
        )
