"""Hilbert Discriminator trend — OHLC-only (Futu-safe).

Simplified Ehlers Hilbert transform proxy: in-phase / quadrature from
3-bar smoothed price differences. Long when the discriminator (in-phase
dominant) is positive. Distinct from sinewave, mama, cyber_cycle, and
roofing.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import atan2, cos

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _hilbert_disc(closes: list[float]) -> float | None:
    """Return discriminator in [-1, 1]: cos(phase) proxy from I/Q."""
    if len(closes) < 10:
        return None
    # 4-bar WMA smoother
    smooth = []
    for i in range(3, len(closes)):
        s = (4 * closes[i] + 3 * closes[i - 1] + 2 * closes[i - 2] + closes[i - 3]) / 10.0
        smooth.append(s)
    if len(smooth) < 7:
        return None
    # In-phase / quadrature (Ehlers Homodyne Discriminator lite)
    detrender = []
    for i in range(6, len(smooth)):
        d = (
            0.0962 * smooth[i]
            + 0.5769 * smooth[i - 2]
            - 0.5769 * smooth[i - 4]
            - 0.0962 * smooth[i - 6]
        )
        detrender.append(d)
    if len(detrender) < 7:
        return None
    i_val = detrender[-1]
    q_val = (
        0.0962 * detrender[-1]
        + 0.5769 * detrender[-3]
        - 0.5769 * detrender[-5]
        - 0.0962 * detrender[-7]
    )
    phase = atan2(q_val, i_val) if (i_val != 0 or q_val != 0) else 0.0
    return cos(phase)


class HilbertModel(QuantModel):
    """Long-only Hilbert discriminator strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_disc: float = 0.0,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_disc = min_disc
        self._scale = scale

    @property
    def name(self) -> str:
        return "hilbert"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = 60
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
        disc = _hilbert_disc(closes)
        if disc is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "hilbert_undefined"},
            )
        # Also require recent price up so we don't long on cos(phase) alone in downtrends
        ret = closes[-1] / closes[-20] - 1.0 if closes[-20] > 0 else 0.0
        if disc < self._min_disc or ret <= 0:
            hard = 0.0
        else:
            hard = min(1.0, (disc - self._min_disc) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "disc": disc,
                "ret20": ret,
                "hard": hard,
                "tilt": self._tilt,
                "min_disc": self._min_disc,
                "scale": self._scale,
            },
        )
