"""MESA Adaptive Moving Average distance — OHLC-only (Futu-safe).

Simplified Ehlers MAMA: Hilbert-like phase via atan2 of smoothed
differences, then adaptive alpha between fast/slow limits. Long when
(close − MAMA) / close is *above* a floor, distinct from kama, frama,
vidya, mcginley, and alma.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import atan2, pi

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _mama(closes: list[float], fastlimit: float, slowlimit: float) -> float | None:
    n = len(closes)
    if n < 20 or not (0 < slowlimit <= fastlimit <= 1):
        return None
    # Homodyne discriminator (Ehlers) on price detrend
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
    phase = [0.0] * n
    mama = [closes[0]] * n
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
        i2[i] = i1[i] - j_q[i]
        q2[i] = q1[i] + j_i[i]
        i2[i] = 0.2 * i2[i] + 0.8 * i2[i - 1]
        q2[i] = 0.2 * q2[i] + 0.8 * q2[i - 1]
        re_[i] = i2[i] * i2[i - 1] + q2[i] * q2[i - 1]
        im_[i] = i2[i] * q2[i - 1] - q2[i] * i2[i - 1]
        re_[i] = 0.2 * re_[i] + 0.8 * re_[i - 1]
        im_[i] = 0.2 * im_[i] + 0.8 * im_[i - 1]
        if im_[i] != 0 and re_[i] != 0:
            period[i] = 360.0 / (atan2(im_[i], re_[i]) * 180.0 / pi) if atan2(im_[i], re_[i]) != 0 else period[i - 1]
        if period[i] > 1.5 * period[i - 1] and period[i - 1] > 0:
            period[i] = 1.5 * period[i - 1]
        if period[i] < 0.67 * period[i - 1] and period[i - 1] > 0:
            period[i] = 0.67 * period[i - 1]
        period[i] = max(6.0, min(50.0, period[i]))
        period[i] = 0.2 * period[i] + 0.8 * period[i - 1]
        smooth_period[i] = 0.33 * period[i] + 0.67 * smooth_period[i - 1]
        if i1[i] != 0:
            phase[i] = atan2(q1[i], i1[i]) * 180.0 / pi
        delta_phase = phase[i - 1] - phase[i]
        if delta_phase < 1.0:
            delta_phase = 1.0
        alpha = fastlimit / delta_phase
        if alpha < slowlimit:
            alpha = slowlimit
        if alpha > fastlimit:
            alpha = fastlimit
        mama[i] = alpha * closes[i] + (1.0 - alpha) * mama[i - 1]
    return mama[-1]


class MamaModel(QuantModel):
    """Long-only MAMA distance strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        fastlimit: float = 0.5,
        slowlimit: float = 0.05,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.04,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if not (0 < slowlimit <= fastlimit <= 1):
            raise ValueError("invalid fast/slow limits")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fastlimit = fastlimit
        self._slowlimit = slowlimit
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "mama"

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
        m = _mama(closes, self._fastlimit, self._slowlimit)
        c = closes[-1]
        if m is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "mama_undefined"},
            )
        dist = (c - m) / c
        if dist < self._min_dist:
            hard = 0.0
        else:
            hard = min(1.0, (dist - self._min_dist) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "dist": dist,
                "mama": m,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "fastlimit": self._fastlimit,
                "slowlimit": self._slowlimit,
            },
        )
