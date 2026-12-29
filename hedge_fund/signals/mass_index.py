"""Mass Index — OHLC only (Futu-safe).

Mass Index = sum of EMA(high−low) / EMA(EMA(high−low)) over lookback.
Long when MI is *above* a floor (range expansion / bulge), distinct from
atr_ratio (single ATR/close) and vol_contraction (narrowing ranges).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(values: list[float], span: int) -> list[float]:
    alpha = 2.0 / (span + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


class MassIndexModel(QuantModel):
    """Long-only Mass Index bulge strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        ema_days: int = 9,
        lookback_days: int = 25,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_mi: float = 27.0,
        scale: float = 3.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if ema_days < 2 or lookback_days < 5:
            raise ValueError("ema_days >= 2 and lookback_days >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._ema_days = ema_days
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_mi = min_mi
        self._scale = scale

    @property
    def name(self) -> str:
        return "mass_index"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + self._ema_days * 2 + 5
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
        ranges = []
        for b in bars:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            if h <= 0 or l <= 0 or h < l:
                continue
            ranges.append(h - l)
        if len(ranges) < need:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_ranges"},
            )
        e1 = _ema(ranges, self._ema_days)
        e2 = _ema(e1, self._ema_days)
        ratios = []
        for a, b in zip(e1, e2):
            if b <= 1e-12:
                continue
            ratios.append(a / b)
        if len(ratios) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_ratios"},
            )
        mi = sum(ratios[-self._lookback_days :])
        if mi < self._min_mi:
            hard = 0.0
        else:
            hard = min(1.0, (mi - self._min_mi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "mi": mi,
                "hard": hard,
                "tilt": self._tilt,
                "min_mi": self._min_mi,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "ema_days": self._ema_days,
            },
        )
