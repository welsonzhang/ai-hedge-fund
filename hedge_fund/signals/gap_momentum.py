"""Cumulative gap momentum — OHLC-only (Futu-safe).

score = sum(open_t/close_{t-1} - 1) over lookback (cumulative overnight gaps).
Long when cum-gap exceeds a floor and close trend is positive.
Distinct from overnight_gap, overnight_drift, gap_fade, and gap_thrust.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class GapMomentumModel(QuantModel):
    """Long-only cumulative overnight-gap momentum strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_gap: float = 0.01,
        scale: float = 0.04,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_gap = min_gap
        self._scale = scale

    @property
    def name(self) -> str:
        return "gap_momentum"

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
        window = bars[-(self._lookback_days + 1) :]
        gaps = []
        for i in range(1, len(window)):
            prev_c = float(window[i - 1].close)
            o = float(window[i].open)
            if prev_c <= 0 or o <= 0:
                continue
            gaps.append(o / prev_c - 1.0)
        if len(gaps) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_gaps"},
            )
        cum_gap = sum(gaps[-self._lookback_days :])
        close_ret = float(window[-1].close) / float(window[0].close) - 1.0 if float(window[0].close) > 0 else 0.0
        if cum_gap <= self._min_gap or close_ret <= 0:
            hard = 0.0
        else:
            hard = min(1.0, (cum_gap - self._min_gap) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cum_gap": cum_gap,
                "close_ret": close_ret,
                "hard": hard,
                "tilt": self._tilt,
                "min_gap": self._min_gap,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
