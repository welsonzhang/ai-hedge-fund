"""ATR breakout strength — OHLC only (Futu-safe).

Long when close is near the lookback high *and* recent true range is expanding
vs its average (breakout with rising volatility). Distinct from Donchian
(proximity only) and residual momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class AtrBreakoutModel(QuantModel):
    """Long-only ATR-expansion breakout near lookback highs."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 55,
        atr_days: int = 14,
        min_bars: int = 40,
        tilt: float = 0.5,
        soft_floor: float = 0.95,
        min_atr_ratio: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2 or atr_days < 2:
            raise ValueError("lookback_days and atr_days must be >= 2")
        if not 0.0 < soft_floor < 1.0:
            raise ValueError("soft_floor must be in (0, 1)")
        if min_atr_ratio <= 0:
            raise ValueError("min_atr_ratio must be positive")
        self._lookback_days = lookback_days
        self._atr_days = atr_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._soft_floor = soft_floor
        self._min_atr_ratio = min_atr_ratio

    @property
    def name(self) -> str:
        return "atr_breakout"

    @staticmethod
    def _true_ranges(bars) -> list[float]:
        trs: list[float] = []
        prev_close = None
        for b in bars:
            high = float(getattr(b, "high", b.close) or b.close)
            low = float(getattr(b, "low", b.close) or b.close)
            close = float(b.close)
            if high <= 0 or low <= 0 or close <= 0:
                return []
            ranges = [high - low]
            if prev_close is not None:
                ranges.append(abs(high - prev_close))
                ranges.append(abs(low - prev_close))
            trs.append(max(ranges))
            prev_close = close
        return trs

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._lookback_days, self._atr_days) + 2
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
        window = bars[-self._lookback_days :]
        highs = [float(getattr(b, "high", b.close) or b.close) for b in window]
        closes = [float(b.close) for b in window]
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        channel_high = max(highs)
        last = closes[-1]
        proximity = last / channel_high if channel_high > 0 else 0.0
        trs = self._true_ranges(bars[-(self._atr_days + 1) :])
        if len(trs) < self._atr_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_tr"},
            )
        atr = sum(trs[-self._atr_days :]) / self._atr_days
        last_tr = trs[-1]
        atr_ratio = (last_tr / atr) if atr > 1e-12 else 0.0
        if proximity < self._soft_floor or atr_ratio < self._min_atr_ratio:
            hard = 0.0
        else:
            prox_hard = (proximity - self._soft_floor) / (1.0 - self._soft_floor)
            vol_hard = min(1.0, (atr_ratio - self._min_atr_ratio) / max(1e-9, 2.0 - self._min_atr_ratio))
            hard = min(1.0, 0.5 * prox_hard + 0.5 * vol_hard)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "proximity": proximity,
                "atr": atr,
                "atr_ratio": atr_ratio,
                "hard": hard,
                "tilt": self._tilt,
                "soft_floor": self._soft_floor,
                "min_atr_ratio": self._min_atr_ratio,
            },
        )
