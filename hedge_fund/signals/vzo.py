"""Volume Zone Oscillator — OHLC+volume (Futu-safe).

VZO = 100 * EMA(±volume) / EMA(volume), signed by close direction.
Long when VZO is *above* a floor, distinct from mfi, obv, twiggs_mf,
and relative_volume.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(vals: list[float], period: int) -> list[float]:
    if not vals or period < 1:
        return []
    alpha = 2.0 / (period + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


def _vzo(closes: list[float], volumes: list[float], period: int) -> float | None:
    if len(closes) < period + 2 or len(volumes) != len(closes):
        return None
    signed = [0.0]
    for i in range(1, len(closes)):
        if closes[i] > closes[i - 1]:
            signed.append(volumes[i])
        elif closes[i] < closes[i - 1]:
            signed.append(-volumes[i])
        else:
            signed.append(0.0)
    num = _ema(signed, period)
    den = _ema(volumes, period)
    if not num or not den or abs(den[-1]) < 1e-12:
        return None
    return 100.0 * num[-1] / den[-1]


class VzoModel(QuantModel):
    """Long-only Volume Zone Oscillator strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_vzo: float = 0.0,
        scale: float = 40.0,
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
        self._min_vzo = min_vzo
        self._scale = scale

    @property
    def name(self) -> str:
        return "vzo"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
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
        volumes = [float(getattr(b, "volume", 0.0) or 0.0) for b in bars]
        if sum(volumes) < 1e-9:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "no_volume"},
            )
        vzo = _vzo(closes, volumes, self._lookback_days)
        if vzo is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "vzo_undefined"},
            )
        if vzo < self._min_vzo:
            hard = 0.0
        else:
            hard = min(1.0, (vzo - self._min_vzo) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vzo": vzo,
                "hard": hard,
                "tilt": self._tilt,
                "min_vzo": self._min_vzo,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
