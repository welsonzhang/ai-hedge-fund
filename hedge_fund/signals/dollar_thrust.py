"""Dollar-volume thrust — OHLC-only (Futu-safe).

up_dollar / (up_dollar + down_dollar) over lookback, where dollar = |ret| * close * volume
proxy close*volume on signed days. Distinct from volume_thrust, net_pressure,
and relative_volume.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class DollarThrustModel(QuantModel):
    """Long when dollar-volume thrust exceeds a floor."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_thrust: float = 0.55,
        scale: float = 0.2,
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
        self._min_thrust = min_thrust
        self._scale = scale

    @property
    def name(self) -> str:
        return "dollar_thrust"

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
        up = 0.0
        down = 0.0
        for i in range(1, len(window)):
            prev = float(window[i - 1].close)
            cur = float(window[i].close)
            vol = float(window[i].volume)
            if prev <= 0 or vol <= 0:
                continue
            ret = cur / prev - 1.0
            dollar = cur * vol
            if ret > 0:
                up += dollar
            elif ret < 0:
                down += dollar
        tot = up + down
        if tot <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_dollar"},
            )
        thrust = up / tot
        if thrust <= self._min_thrust:
            hard = 0.0
        else:
            hard = min(1.0, (thrust - self._min_thrust) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "thrust": thrust,
                "up_dollar": up,
                "down_dollar": down,
                "hard": hard,
                "tilt": self._tilt,
                "min_thrust": self._min_thrust,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
