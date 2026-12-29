"""MESA phase rate — OHLC-only (Futu-safe).

Homodyne I/Q phase delta (cycle turning rate). Long when phase is
*advancing* and close is above a short SMA — distinct from sinewave
(level of sine), hilbert (cos discriminator), and mama (adaptive MA).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import atan2, pi

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _mesa_dphase(closes: list[float]) -> float | None:
    """Return last phase delta in radians, or None."""
    n = len(closes)
    if n < 40:
        return None
    smooth = [0.0] * n
    detrender = [0.0] * n
    i1 = [0.0] * n
    q1 = [0.0] * n
    period = [0.0] * n
    phases: list[float] = []
    for i in range(6, n):
        smooth[i] = (4 * closes[i] + 3 * closes[i - 1] + 2 * closes[i - 2] + closes[i - 3]) / 10.0
        detrender[i] = (
            0.0962 * smooth[i]
            + 0.5769 * smooth[i - 2]
            - 0.5769 * smooth[i - 4]
            - 0.0962 * smooth[i - 6]
        ) * (0.075 * period[i - 1] + 0.54)
        q1[i] = (
            0.0962 * detrender[i]
            + 0.5769 * detrender[i - 2]
            - 0.5769 * detrender[i - 4]
            - 0.0962 * detrender[i - 6]
        ) * (0.075 * period[i - 1] + 0.54)
        i1[i] = detrender[i - 3]
        phase = atan2(q1[i], i1[i]) if (q1[i] != 0 or i1[i] != 0) else 0.0
        phases.append(phase)
        # crude period update for detrender gain
        if i > 6 and phases[-1] != phases[-2]:
            dp = phases[-1] - phases[-2]
            while dp > pi:
                dp -= 2 * pi
            while dp < -pi:
                dp += 2 * pi
            if dp != 0:
                period[i] = abs(2 * pi / dp)
            period[i] = max(6.0, min(50.0, period[i] if period[i] else period[i - 1]))
            period[i] = 0.2 * period[i] + 0.8 * period[i - 1]
        else:
            period[i] = period[i - 1] if period[i - 1] else 15.0
    if len(phases) < 2:
        return None
    dp = phases[-1] - phases[-2]
    while dp > pi:
        dp -= 2 * pi
    while dp < -pi:
        dp += 2 * pi
    return dp


class MesaPhaseModel(QuantModel):
    """Long-only MESA phase-rate strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        sma_days: int = 20,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_dphase: float = 0.0,
        scale: float = 0.2,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if sma_days < 2:
            raise ValueError("sma_days must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._sma_days = sma_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dphase = min_dphase
        self._scale = scale

    @property
    def name(self) -> str:
        return "mesa_phase"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = 80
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
        dphase = _mesa_dphase(closes)
        if dphase is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "phase_undefined"},
            )
        sma = sum(closes[-self._sma_days :]) / self._sma_days
        above = closes[-1] > sma
        if not above or dphase < self._min_dphase:
            hard = 0.0
        else:
            hard = min(1.0, (dphase - self._min_dphase) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "dphase": dphase,
                "above_sma": above,
                "hard": hard,
                "tilt": self._tilt,
                "min_dphase": self._min_dphase,
                "scale": self._scale,
                "sma_days": self._sma_days,
            },
        )
