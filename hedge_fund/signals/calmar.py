"""Calmar-like ratio — OHLC-only (Futu-safe).

Score = lookback total return / max drawdown over the same window.
Long when score exceeds a floor. Distinct from ulcer, sortino, residual_sharpe.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _calmar(closes: list[float], lookback: int) -> float | None:
    if lookback < 10 or len(closes) < lookback:
        return None
    window = closes[-lookback:]
    if window[0] <= 0:
        return None
    ret = window[-1] / window[0] - 1.0
    peak = window[0]
    max_dd = 0.0
    for c in window:
        if c > peak:
            peak = c
        if peak > 0:
            dd = 1.0 - c / peak
            if dd > max_dd:
                max_dd = dd
    if max_dd <= 1e-12:
        return 10.0 if ret > 0 else None
    return ret / max_dd


class CalmarModel(QuantModel):
    """Long-only high Calmar strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_calmar: float = 1.0,
        scale: float = 3.0,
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
        self._min_calmar = min_calmar
        self._scale = scale

    @property
    def name(self) -> str:
        return "calmar"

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
        score = _calmar(closes, self._lookback_days)
        if score is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "calmar_undefined"},
            )
        if score <= self._min_calmar:
            hard = 0.0
        else:
            hard = min(1.0, (score - self._min_calmar) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "calmar": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_calmar": self._min_calmar,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
