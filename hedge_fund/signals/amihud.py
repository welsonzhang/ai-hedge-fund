"""Amihud illiquidity improvement — OHLC+volume only (Futu-safe).

Long when the latest Amihud (|ret|/dollar-vol) is *below* its own trailing
median (liquidity improving vs self). Distinct from relative_volume and
volume_trend.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class AmihudModel(QuantModel):
    """Long-only Amihud-improvement (self-relative) strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 45,
        tilt: float = 0.5,
        scale: float = 0.5,
        max_ratio: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if scale <= 0 or max_ratio <= 0:
            raise ValueError("scale and max_ratio must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._max_ratio = max_ratio

    @property
    def name(self) -> str:
        return "amihud"

    @staticmethod
    def _daily_amihud(prev_close: float, close: float, volume: float) -> float | None:
        if prev_close <= 0 or close <= 0 or volume <= 0:
            return None
        dollar = close * volume
        if dollar <= 1e-12:
            return None
        return abs(close / prev_close - 1.0) / dollar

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
        vals: list[float] = []
        for i in range(1, len(window)):
            a = self._daily_amihud(
                float(window[i - 1].close),
                float(window[i].close),
                float(getattr(window[i], "volume", 0) or 0),
            )
            if a is not None:
                vals.append(a)
        if len(vals) < max(5, self._lookback_days // 2):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_amihud"},
            )
        latest = vals[-1]
        hist = sorted(vals[:-1]) if len(vals) > 1 else vals
        median = hist[len(hist) // 2]
        ratio = (latest / median) if median > 1e-18 else 1.0
        if ratio > self._max_ratio:
            hard = 0.0
        else:
            # More improvement (lower ratio) → higher hard.
            hard = min(1.0, (self._max_ratio - ratio) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "amihud": latest,
                "amihud_median": median,
                "amihud_ratio": ratio,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
                "max_ratio": self._max_ratio,
                "lookback_days": self._lookback_days,
            },
        )
