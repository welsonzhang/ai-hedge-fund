"""Volume Oscillator — volume-only (Futu-safe).

VO = (EMA(vol, fast) − EMA(vol, slow)) / EMA(vol, slow). Long when VO is
*above* a floor (short-term volume surge), distinct from relative_volume
(spot vs avg), OBV (cumulative signed), and force_index (vol·ΔP).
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


class VolOscModel(QuantModel):
    """Long-only Volume Oscillator strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        fast_days: int = 5,
        slow_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_vo: float = 0.0,
        scale: float = 0.30,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast_days < 2 or slow_days <= fast_days:
            raise ValueError("invalid ema spans")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast_days = fast_days
        self._slow_days = slow_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_vo = min_vo
        self._scale = scale

    @property
    def name(self) -> str:
        return "vol_osc"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow_days + 10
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
        vols = [float(getattr(b, "volume", 0) or 0) for b in bars]
        if sum(vols) <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "no_volume"},
            )
        fast = _ema(vols, self._fast_days)
        slow = _ema(vols, self._slow_days)
        if not fast or not slow or abs(slow[-1]) < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "vo_undefined"},
            )
        vo = (fast[-1] - slow[-1]) / slow[-1]
        if vo < self._min_vo:
            hard = 0.0
        else:
            hard = min(1.0, (vo - self._min_vo) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vo": vo,
                "hard": hard,
                "tilt": self._tilt,
                "min_vo": self._min_vo,
                "scale": self._scale,
                "fast_days": self._fast_days,
                "slow_days": self._slow_days,
            },
        )
