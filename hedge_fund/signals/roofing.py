"""Ehlers Roofing Filter — OHLC-only (Futu-safe).

High-pass (remove drift) then Super Smoother. Long when roofing/close is
*above* a floor, distinct from ssf, decycler, fisher, and cyber_cycle.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import cos, exp, pi, sin

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _highpass(closes: list[float], period: int) -> list[float]:
    if len(closes) < 3:
        return []
    omega = 2.0 * pi / period
    c = cos(omega)
    if abs(c) < 1e-9:
        return []
    alpha = (c + sin(omega) - 1.0) / c
    hp = [0.0, 0.0]
    for i in range(2, len(closes)):
        val = (
            (1.0 - alpha / 2.0) ** 2 * (closes[i] - 2.0 * closes[i - 1] + closes[i - 2])
            + 2.0 * (1.0 - alpha) * hp[i - 1]
            - (1.0 - alpha) ** 2 * hp[i - 2]
        )
        hp.append(val)
    return hp


def _ssf_series(vals: list[float], period: int) -> list[float]:
    if len(vals) < 3 or period < 2:
        return []
    a1 = exp(-1.414 * pi / period)
    b1 = 2.0 * a1 * cos(1.414 * pi / period)
    c2 = b1
    c3 = -a1 * a1
    c1 = 1.0 - c2 - c3
    out = [vals[0], vals[1]]
    for i in range(2, len(vals)):
        out.append(c1 * (vals[i] + vals[i - 1]) / 2.0 + c2 * out[i - 1] + c3 * out[i - 2])
    return out


class RoofingModel(QuantModel):
    """Long-only Ehlers Roofing Filter strength."""

    investment_approach = "long_only"
    horizon_days = 48

    def __init__(
        self,
        *,
        hp_period: int = 48,
        lp_period: int = 10,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_roof: float = 0.0,
        scale: float = 0.02,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if hp_period < 4 or lp_period < 2:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._hp_period = hp_period
        self._lp_period = lp_period
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_roof = min_roof
        self._scale = scale

    @property
    def name(self) -> str:
        return "roofing"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._hp_period + self._lp_period + 20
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
        hp = _highpass(closes, self._hp_period)
        roof = _ssf_series(hp, self._lp_period)
        c = closes[-1]
        if not roof or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "roof_undefined"},
            )
        score = roof[-1] / c
        if score < self._min_roof:
            hard = 0.0
        else:
            hard = min(1.0, (score - self._min_roof) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "roof": roof[-1],
                "score": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_roof": self._min_roof,
                "scale": self._scale,
                "hp_period": self._hp_period,
                "lp_period": self._lp_period,
            },
        )
