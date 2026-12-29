"""Ehlers Sinewave Indicator — OHLC-only (Futu-safe).

Homodyne phase → sine of the dominant cycle. Long when sine is *above*
a floor (and preferably rising vs lead), distinct from fisher, bandpass,
roofing, and cyber_cycle.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import atan2, cos, pi, sin

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _sinewave(closes: list[float]) -> tuple[float, float] | None:
    """Return (sine, lead) at the last bar, or None."""
    n = len(closes)
    if n < 50:
        return None
    smooth = [0.0] * n
    detrender = [0.0] * n
    i1 = [0.0] * n
    q1 = [0.0] * n
    j_i = [0.0] * n
    j_q = [0.0] * n
    i2 = [0.0] * n
    q2 = [0.0] * n
    re_ = [0.0] * n
    im_ = [0.0] * n
    period = [0.0] * n
    smooth_period = [0.0] * n
    for i in range(6, n):
        smooth[i] = (4 * closes[i] + 3 * closes[i - 1] + 2 * closes[i - 2] + closes[i - 3]) / 10.0
        detrender[i] = (
            (0.0962 * smooth[i] + 0.5769 * smooth[i - 2] - 0.5769 * smooth[i - 4] - 0.0962 * smooth[i - 6])
            * (0.075 * period[i - 1] + 0.54)
        )
        q1[i] = (
            (0.0962 * detrender[i] + 0.5769 * detrender[i - 2] - 0.5769 * detrender[i - 4] - 0.0962 * detrender[i - 6])
            * (0.075 * period[i - 1] + 0.54)
        )
        i1[i] = detrender[i - 3]
        j_i[i] = (
            (0.0962 * i1[i] + 0.5769 * i1[i - 2] - 0.5769 * i1[i - 4] - 0.0962 * i1[i - 6])
            * (0.075 * period[i - 1] + 0.54)
        )
        j_q[i] = (
            (0.0962 * q1[i] + 0.5769 * q1[i - 2] - 0.5769 * q1[i - 4] - 0.0962 * q1[i - 6])
            * (0.075 * period[i - 1] + 0.54)
        )
        i2[i] = 0.2 * (i1[i] - j_q[i]) + 0.8 * i2[i - 1]
        q2[i] = 0.2 * (q1[i] + j_i[i]) + 0.8 * q2[i - 1]
        re_[i] = 0.2 * (i2[i] * i2[i - 1] + q2[i] * q2[i - 1]) + 0.8 * re_[i - 1]
        im_[i] = 0.2 * (i2[i] * q2[i - 1] - q2[i] * i2[i - 1]) + 0.8 * im_[i - 1]
        if im_[i] != 0.0 and re_[i] != 0.0:
            ang = atan2(im_[i], re_[i])
            if ang != 0.0:
                period[i] = 360.0 / (ang * 180.0 / pi)
        if period[i] > 1.5 * period[i - 1] > 0:
            period[i] = 1.5 * period[i - 1]
        if 0 < period[i] < 0.67 * period[i - 1]:
            period[i] = 0.67 * period[i - 1]
        period[i] = max(6.0, min(50.0, period[i] if period[i] else period[i - 1]))
        period[i] = 0.2 * period[i] + 0.8 * period[i - 1]
        smooth_period[i] = 0.33 * period[i] + 0.67 * smooth_period[i - 1]

    sp = max(smooth_period[-1], 6.0)
    dc_period = int(sp + 0.5)
    real = 0.0
    imag = 0.0
    for j in range(dc_period):
        idx = n - 1 - j
        if idx < 0:
            break
        angle = (j * 360.0 / sp) * pi / 180.0
        real += sin(angle) * closes[idx]
        imag += cos(angle) * closes[idx]
    if abs(imag) > 1e-12:
        dc_phase = atan2(real, imag) * 180.0 / pi + 90.0
    else:
        dc_phase = 90.0 if real > 0 else -90.0
    dc_phase += 360.0 / sp
    if dc_phase > 315.0:
        dc_phase -= 360.0
    sine = sin(dc_phase * pi / 180.0)
    lead = sin((dc_phase + 45.0) * pi / 180.0)
    return sine, lead


class SinewaveModel(QuantModel):
    """Long-only Ehlers Sinewave strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_sine: float = 0.0,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_sine = min_sine
        self._scale = scale

    @property
    def name(self) -> str:
        return "sinewave"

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
        out = _sinewave(closes)
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "sine_undefined"},
            )
        sine, lead = out
        score = sine
        if score < self._min_sine:
            hard = 0.0
        else:
            hard = min(1.0, (score - self._min_sine) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "sine": sine,
                "lead": lead,
                "hard": hard,
                "tilt": self._tilt,
                "min_sine": self._min_sine,
                "scale": self._scale,
            },
        )
