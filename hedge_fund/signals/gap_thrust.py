"""Gap thrust — OHLC-only (Futu-safe).

Long when overnight gap is *up* above a floor and the day's close sits in
the upper fraction of the H–L range (thrust confirmation). Distinct from
overnight_gap (gap size alone), gap_fade (fade), and body_ratio.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _gap_thrust(
    opens: list[float],
    highs: list[float],
    lows: list[float],
    closes: list[float],
) -> tuple[float, float] | None:
    if len(closes) < 2:
        return None
    prev_c = closes[-2]
    o = opens[-1]
    h = highs[-1]
    l = lows[-1]
    c = closes[-1]
    if prev_c <= 0 or h <= l:
        return None
    gap = (o - prev_c) / prev_c
    thrust = (c - l) / (h - l)
    return gap, thrust


class GapThrustModel(QuantModel):
    """Long-only gap-thrust strength."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_gap: float = 0.005,
        min_thrust: float = 0.6,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_gap = min_gap
        self._min_thrust = min_thrust
        self._scale = scale

    @property
    def name(self) -> str:
        return "gap_thrust"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = 40
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, 5):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        opens = [float(getattr(b, "open", b.close) or b.close) for b in bars]
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        closes = [float(b.close) for b in bars]
        out = _gap_thrust(opens, highs, lows, closes)
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "gap_undefined"},
            )
        gap, thrust = out
        if gap < self._min_gap or thrust < self._min_thrust:
            hard = 0.0
        else:
            hard = min(1.0, (gap - self._min_gap) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "gap": gap,
                "thrust": thrust,
                "hard": hard,
                "tilt": self._tilt,
                "min_gap": self._min_gap,
                "min_thrust": self._min_thrust,
                "scale": self._scale,
            },
        )
