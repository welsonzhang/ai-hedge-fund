"""Ease of Movement — OHLC+volume (Futu-safe).

EMV = ((H+L)/2 − prior mid) / (volume / (H−L)), optionally SMA-smoothed.
Long when smoothed EMV is *above* a floor (price advancing on light volume),
distinct from relative_volume, amihud, and force_index.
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


class EmvModel(QuantModel):
    """Long-only Ease of Movement strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        smooth_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        min_emv: float = 0.0,
        scale: float = 1.0,
        vol_scale: float = 1e6,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if smooth_days < 1:
            raise ValueError("smooth_days must be >= 1")
        if scale <= 0 or vol_scale <= 0:
            raise ValueError("scale/vol_scale must be positive")
        self._smooth_days = smooth_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_emv = min_emv
        self._scale = scale
        self._vol_scale = vol_scale

    @property
    def name(self) -> str:
        return "emv"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._smooth_days + 5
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
        raw: list[float] = []
        for i in range(1, len(bars)):
            prev = bars[i - 1]
            cur = bars[i]
            h = float(getattr(cur, "high", cur.close) or cur.close)
            l = float(getattr(cur, "low", cur.close) or cur.close)
            ph = float(getattr(prev, "high", prev.close) or prev.close)
            pl = float(getattr(prev, "low", prev.close) or prev.close)
            vol = float(getattr(cur, "volume", 0) or 0)
            span = h - l
            if span <= 1e-12 or vol <= 0:
                continue
            mid_move = 0.5 * (h + l) - 0.5 * (ph + pl)
            box = (vol / self._vol_scale) / span
            if box <= 1e-12:
                continue
            raw.append(mid_move / box)
        if len(raw) < self._smooth_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_emv"},
            )
        emv = _sma(raw, self._smooth_days)
        if emv < self._min_emv:
            hard = 0.0
        else:
            hard = min(1.0, (emv - self._min_emv) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "emv": emv,
                "hard": hard,
                "tilt": self._tilt,
                "min_emv": self._min_emv,
                "scale": self._scale,
                "smooth_days": self._smooth_days,
            },
        )
