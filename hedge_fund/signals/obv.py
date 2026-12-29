"""On-Balance Volume trend — OHLC+volume only (Futu-safe).

Long when OBV lookback return is positive (volume confirming price). Distinct
from cmf (CLV×volume sum), volume_trend (volume avgs), and price momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class ObvModel(QuantModel):
    """Long-only OBV lookback momentum."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 45,
        tilt: float = 0.5,
        scale: float = 0.20,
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
        self._scale = scale

    @property
    def name(self) -> str:
        return "obv"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 1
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
        window = bars[-(self._lookback_days + 1) :]
        obv = 0.0
        series = [0.0]
        for i in range(1, len(window)):
            prev_c = float(window[i - 1].close)
            c = float(window[i].close)
            v = float(getattr(window[i], "volume", 0) or 0)
            if prev_c <= 0 or c <= 0 or v < 0:
                series.append(obv)
                continue
            if c > prev_c:
                obv += v
            elif c < prev_c:
                obv -= v
            series.append(obv)
        first, last = series[0], series[-1]
        # Use signed change scaled by lookback volume level.
        vol_level = sum(float(getattr(b, "volume", 0) or 0) for b in window[1:]) / max(1, len(window) - 1)
        if vol_level <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_volume"},
            )
        ret = (last - first) / (vol_level * self._lookback_days)
        hard = 0.0 if ret <= 0 else min(1.0, ret / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "obv_return": ret,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
