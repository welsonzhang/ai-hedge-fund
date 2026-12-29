"""DeMarker — OHLC only (Futu-safe).

DeMax = max(high − prior high, 0); DeMin = max(prior low − low, 0).
DeM = SMA(DeMax) / (SMA(DeMax)+SMA(DeMin)). Long when DeM is *below* a
ceiling (oversold exhaustion), distinct from stochastic (%K of close) and
aroon (time-since extreme).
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


class DemarkerModel(QuantModel):
    """Long-only DeMarker oversold strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        max_dem: float = 0.30,
        scale: float = 0.30,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if not 0.0 < max_dem < 1.0:
            raise ValueError("max_dem must be in (0, 1)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_dem = max_dem
        self._scale = scale

    @property
    def name(self) -> str:
        return "demarker"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 5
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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        if any(x <= 0 for x in highs + lows):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        demax: list[float] = []
        demin: list[float] = []
        for i in range(1, len(bars)):
            demax.append(max(highs[i] - highs[i - 1], 0.0))
            demin.append(max(lows[i - 1] - lows[i], 0.0))
        if len(demax) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_series"},
            )
        up = _sma(demax, self._lookback_days)
        dn = _sma(demin, self._lookback_days)
        denom = up + dn
        dem = 0.5 if denom <= 1e-12 else up / denom
        if dem > self._max_dem:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_dem - dem) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "dem": dem,
                "hard": hard,
                "tilt": self._tilt,
                "max_dem": self._max_dem,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
