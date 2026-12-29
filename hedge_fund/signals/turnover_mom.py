"""Turnover-conditioned momentum — OHLC-only (Futu-safe).

Sum of close-to-close returns on days whose dollar volume (close*volume) is
above the lookback median. Long when that liquidity-conditional return exceeds
a floor. Distinct from relative_volume, volume_thrust, dollar_thrust,
volume_resid, and raw momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from statistics import median

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class TurnoverMomModel(QuantModel):
    """Long when high-turnover days show positive cumulative return."""

    investment_approach = "long_only"
    horizon_days = 21

    def __init__(
        self,
        *,
        lookback_days: int = 42,
        min_bars: int = 50,
        tilt: float = 0.5,
        min_sum: float = 0.02,
        scale: float = 0.08,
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
        self._min_sum = min_sum
        self._scale = scale

    @property
    def name(self) -> str:
        return "turnover_mom"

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
        dollars: list[float] = []
        rets: list[float] = []
        for i in range(1, len(window)):
            prev = float(window[i - 1].close)
            cur = float(window[i].close)
            vol = float(window[i].volume)
            if prev <= 0 or cur <= 0 or vol <= 0:
                continue
            dollars.append(cur * vol)
            rets.append(cur / prev - 1.0)
        if len(dollars) < 10:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_pairs"},
            )
        med = median(dollars)
        if med <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_median"},
            )
        hi_sum = sum(r for d, r in zip(dollars, rets) if d >= med)
        if hi_sum <= self._min_sum:
            hard = 0.0
        else:
            hard = min(1.0, (hi_sum - self._min_sum) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "hi_sum": hi_sum,
                "median_dollar": med,
                "n_hi": sum(1 for d in dollars if d >= med),
                "hard": hard,
                "tilt": self._tilt,
                "min_sum": self._min_sum,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
