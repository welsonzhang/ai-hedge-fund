"""Drawdown recovery — OHLC-only (Futu-safe).

recovery = 1 - current_dd / max_dd_in_window (how far back from trough toward peak).
Long when recovery exceeds a floor and lookback return > 0.
Distinct from calmar, ulcer, downside_capture, and close_percentile.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class DrawdownRecoveryModel(QuantModel):
    """Long-only recovering-from-drawdown + positive return strength."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        lookback_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_recovery: float = 0.5,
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
        self._min_recovery = min_recovery
        self._scale = scale

    @property
    def name(self) -> str:
        return "drawdown_recovery"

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
        closes = [float(b.close) for b in bars[-self._lookback_days :]]
        if len(closes) < self._lookback_days or closes[0] <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_closes"},
            )
        peak = closes[0]
        max_dd = 0.0
        for c in closes:
            if c > peak:
                peak = c
            if peak > 0:
                dd = 1.0 - c / peak
                if dd > max_dd:
                    max_dd = dd
        cur_peak = max(closes)
        cur_dd = 0.0 if cur_peak <= 0 else 1.0 - closes[-1] / cur_peak
        if max_dd <= 1e-12:
            recovery = 1.0
        else:
            recovery = max(0.0, 1.0 - cur_dd / max_dd)
        total_ret = closes[-1] / closes[0] - 1.0
        if total_ret <= 0 or recovery <= self._min_recovery:
            hard = 0.0
        else:
            hard = min(1.0, (recovery - self._min_recovery) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "recovery": recovery,
                "cur_dd": cur_dd,
                "max_dd": max_dd,
                "lookback_ret": total_ret,
                "hard": hard,
                "tilt": self._tilt,
                "min_recovery": self._min_recovery,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
