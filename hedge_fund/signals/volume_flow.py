"""Volume Flow Indicator (VFI) — OHLC+volume (Futu-safe).

Klinger-adjacent money-flow: signed volume when typical-price move
exceeds a volatility cutoff. Long when VFI is positive. Distinct from
cmf, obv, klinger, and twiggs_mf.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log, sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _vfi(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    volumes: list[float],
    period: int,
    coef: float,
) -> float | None:
    n = len(closes)
    if period < 5 or n < period + 5:
        return None
    typical = [(h + l + c) / 3.0 for h, l, c in zip(highs, lows, closes)]
    # interperiod log returns of typical for cutoff
    log_rets = []
    for i in range(1, n):
        if typical[i - 1] > 0 and typical[i] > 0:
            log_rets.append(log(typical[i] / typical[i - 1]))
        else:
            log_rets.append(0.0)
    if len(log_rets) < period:
        return None
    window = log_rets[-period:]
    mean = sum(window) / period
    var = sum((x - mean) ** 2 for x in window) / period
    cutoff = coef * sqrt(var) if var > 0 else 0.0
    # VFI sum over period
    vfi = 0.0
    for i in range(n - period, n):
        move = log_rets[i - 1] if i >= 1 else 0.0
        v = volumes[i]
        if move > cutoff:
            vfi += v
        elif move < -cutoff:
            vfi -= v
    vol_avg = sum(volumes[-period:]) / period
    if vol_avg <= 0:
        return None
    return vfi / (vol_avg * period)


class VolumeFlowModel(QuantModel):
    """Long-only Volume Flow Indicator strength."""

    investment_approach = "long_only"
    horizon_days = 26

    def __init__(
        self,
        *,
        lookback_days: int = 26,
        coef: float = 0.2,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_vfi: float = 0.0,
        scale: float = 0.3,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5 or coef <= 0:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._coef = coef
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_vfi = min_vfi
        self._scale = scale

    @property
    def name(self) -> str:
        return "volume_flow"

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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        closes = [float(b.close) for b in bars]
        volumes = [float(getattr(b, "volume", 0) or 0) for b in bars]
        vfi = _vfi(highs, lows, closes, volumes, self._lookback_days, self._coef)
        if vfi is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "vfi_undefined"},
            )
        if vfi < self._min_vfi:
            hard = 0.0
        else:
            hard = min(1.0, (vfi - self._min_vfi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vfi": vfi,
                "hard": hard,
                "tilt": self._tilt,
                "min_vfi": self._min_vfi,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "coef": self._coef,
            },
        )
