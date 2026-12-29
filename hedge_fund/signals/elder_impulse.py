"""Elder Impulse System — OHLC-only (Futu-safe).

Green impulse when EMA is rising *and* MACD histogram is rising. Long strength
from combined slopes, distinct from macd, ema_spread, elder_ray, and ppo.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(vals: list[float], span: int) -> list[float]:
    if not vals:
        return []
    alpha = 2.0 / (span + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


class ElderImpulseModel(QuantModel):
    """Long-only Elder Impulse green-bar strength."""

    investment_approach = "long_only"
    horizon_days = 13

    def __init__(
        self,
        *,
        ema_days: int = 13,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9,
        min_bars: int = 60,
        tilt: float = 0.5,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if ema_days < 2 or fast < 2 or slow <= fast or signal < 2:
            raise ValueError("invalid EMA/MACD periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._ema_days = ema_days
        self._fast = fast
        self._slow = slow
        self._signal = signal
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale

    @property
    def name(self) -> str:
        return "elder_impulse"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow + self._signal + 20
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
        closes = [float(b.close) for b in bars]
        ema = _ema(closes, self._ema_days)
        ef = _ema(closes, self._fast)
        es = _ema(closes, self._slow)
        macd_line = [a - b for a, b in zip(ef, es)]
        sig = _ema(macd_line, self._signal)
        hist = [m - s for m, s in zip(macd_line, sig)]
        if len(ema) < 2 or len(hist) < 2:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "series_short"},
            )
        ema_slope = (ema[-1] - ema[-2]) / max(abs(ema[-2]), 1e-12)
        hist_slope = hist[-1] - hist[-2]
        c = closes[-1]
        # normalize hist slope by price
        hist_slope_n = hist_slope / max(c, 1e-12)
        if ema_slope <= 0 or hist_slope_n <= 0:
            hard = 0.0
        else:
            combo = min(ema_slope, hist_slope_n)
            hard = min(1.0, combo / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ema_slope": ema_slope,
                "hist_slope": hist_slope_n,
                "hard": hard,
                "tilt": self._tilt,
                "scale": self._scale,
                "ema_days": self._ema_days,
            },
        )
