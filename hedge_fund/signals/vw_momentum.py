"""Volume-weighted momentum — OHLC-only (Futu-safe).

VW-mom = sum(ret_i * vol_i) / sum(vol_i) over lookback.
Long when VW-mom exceeds a floor. Distinct from momentum, volume_flow,
typical_momentum, and relative_volume.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class VwMomentumModel(QuantModel):
    """Long-only volume-weighted return strength."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_mom: float = 0.001,
        scale: float = 0.01,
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
        self._min_mom = min_mom
        self._scale = scale

    @property
    def name(self) -> str:
        return "vw_momentum"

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
        num = 0.0
        den = 0.0
        for i in range(1, len(window)):
            prev = float(window[i - 1].close)
            cur = float(window[i].close)
            vol = max(float(window[i].volume), 0.0)
            if prev <= 0:
                continue
            ret = cur / prev - 1.0
            num += ret * vol
            den += vol
        if den <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_volume"},
            )
        mom = num / den
        if mom <= self._min_mom:
            hard = 0.0
        else:
            hard = min(1.0, (mom - self._min_mom) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vw_mom": mom,
                "hard": hard,
                "tilt": self._tilt,
                "min_mom": self._min_mom,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
