"""Simple price momentum alpha — works with a prices-only data client (Futu)."""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import exp

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class MomentumModel(QuantModel):
    """Long-only price momentum with soft relative weights (no short book).

    Uses only ``get_prices`` so it runs against Futu OpenD without FD keys.
    Maps lookback return through a logistic so weaker names still get a small
    long weight — avoids the cash drag that flat-zero losers caused vs SPY.
    """

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(self, *, lookback_days: int = 120, min_bars: int = 40) -> None:
        self._lookback_days = lookback_days
        self._min_bars = min_bars

    @property
    def name(self) -> str:
        return "momentum"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        start = (date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 2)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        window = bars[-self._lookback_days :]
        first, last = window[0].close, window[-1].close
        if first <= 0 or last <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        ret = last / first - 1.0
        # Logistic in (0, 1]: ~±10% move swings conviction; never shorts.
        conviction = 1.0 / (1.0 + exp(-ret / 0.10))
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={"lookback_return": ret, "bars": len(window)},
        )
