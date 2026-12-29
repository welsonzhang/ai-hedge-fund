"""Awesome Oscillator — OHLC only (Futu-safe).

AO = SMA5(mid) − SMA34(mid) where mid = (H+L)/2. Long when AO is *above*
a floor (short-term mid above long-term mid), distinct from ema_spread
(close EMAs) and macd (close EMA gap).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _sma(values: list[float], span: int) -> float:
    window = values[-span:]
    return sum(window) / len(window)


class AwesomeModel(QuantModel):
    """Long-only Awesome Oscillator strength."""

    investment_approach = "long_only"
    horizon_days = 34

    def __init__(
        self,
        *,
        fast_days: int = 5,
        slow_days: int = 34,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_ao: float = 0.0,
        scale: float = 5.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast_days < 2 or slow_days <= fast_days:
            raise ValueError("need 2 <= fast_days < slow_days")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast_days = fast_days
        self._slow_days = slow_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_ao = min_ao
        self._scale = scale

    @property
    def name(self) -> str:
        return "awesome"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow_days + 5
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
        mids = []
        for b in bars:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            if h <= 0 or l <= 0:
                continue
            mids.append(0.5 * (h + l))
        if len(mids) < self._slow_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_mids"},
            )
        ao = _sma(mids, self._fast_days) - _sma(mids, self._slow_days)
        if ao < self._min_ao:
            hard = 0.0
        else:
            hard = min(1.0, (ao - self._min_ao) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ao": ao,
                "hard": hard,
                "tilt": self._tilt,
                "min_ao": self._min_ao,
                "scale": self._scale,
                "fast_days": self._fast_days,
                "slow_days": self._slow_days,
            },
        )
