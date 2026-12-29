"""Price Channel midpoint distance — OHLC-only (Futu-safe).

Score = (close − mid) / (high − low) of the lookback channel. Long when
close is in the *upper* half of the channel. Distinct from donchian
(proximity to high only), atr_breakout, and close_percentile.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _channel_pos(highs: list[float], lows: list[float], closes: list[float], lookback: int) -> float | None:
    if lookback < 2 or len(closes) < lookback:
        return None
    hh = max(highs[-lookback:])
    ll = min(lows[-lookback:])
    width = hh - ll
    if width <= 0:
        return None
    mid = (hh + ll) / 2.0
    return (closes[-1] - mid) / width


class PriceChannelModel(QuantModel):
    """Long-only price-channel upper-half strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_pos: float = 0.0,
        scale: float = 0.5,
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
        self._min_pos = min_pos
        self._scale = scale

    @property
    def name(self) -> str:
        return "price_channel"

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
        closes = [float(b.close) for b in bars]
        pos = _channel_pos(highs, lows, closes, self._lookback_days)
        if pos is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "channel_undefined"},
            )
        if pos < self._min_pos:
            hard = 0.0
        else:
            hard = min(1.0, (pos - self._min_pos) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "pos": pos,
                "hard": hard,
                "tilt": self._tilt,
                "min_pos": self._min_pos,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
