"""Rate of Change — OHLC only (Futu-safe).

ROC = close / close[lookback] − 1. Long when ROC is *above* a floor
(positive price velocity), distinct from residual_momentum (vs SPY residual)
and return_accel (second difference of returns).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class RocModel(QuantModel):
    """Long-only positive Rate of Change strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 12,
        min_bars: int = 20,
        tilt: float = 0.5,
        min_roc: float = 0.0,
        scale: float = 0.10,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_roc = min_roc
        self._scale = scale

    @property
    def name(self) -> str:
        return "roc"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 2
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
        base = closes[-(self._lookback_days + 1)]
        if base <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_base"},
            )
        roc = closes[-1] / base - 1.0
        if roc < self._min_roc:
            hard = 0.0
        else:
            hard = min(1.0, (roc - self._min_roc) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "roc": roc,
                "hard": hard,
                "tilt": self._tilt,
                "min_roc": self._min_roc,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
