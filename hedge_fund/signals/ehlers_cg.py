"""Ehlers Center of Gravity oscillator — OHLC-only (Futu-safe).

CG = −Σ(i·price) / Σ(price) over lookback; long when CG is rising and
above a floor. Distinct from the omitted `cog` (if present), sma_distance,
and linreg slope.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _cg_series(closes: list[float], lookback: int) -> list[float]:
    out: list[float] = []
    for i in range(lookback - 1, len(closes)):
        window = closes[i - lookback + 1 : i + 1]
        num = sum((j + 1) * window[j] for j in range(lookback))
        den = sum(window)
        if den <= 0:
            out.append(0.0)
        else:
            out.append(-num / den)
    return out


def _ehlers_cg(closes: list[float], lookback: int) -> tuple[float, float] | None:
    if lookback < 3 or len(closes) < lookback + 1:
        return None
    series = _cg_series(closes, lookback)
    if len(series) < 2:
        return None
    return series[-1], series[-1] - series[-2]


class EhlersCgModel(QuantModel):
    """Long-only Ehlers CG oscillator strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 10,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_cg: float = -6.0,
        scale: float = 2.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 3:
            raise ValueError("lookback_days must be >= 3")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_cg = min_cg
        self._scale = scale

    @property
    def name(self) -> str:
        return "ehlers_cg"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 10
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
        out = _ehlers_cg(closes, self._lookback_days)
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "cg_undefined"},
            )
        cg, delta = out
        # Rising CG from a deep trough → early cycle turn
        if delta <= 0 or cg < self._min_cg:
            hard = 0.0
        else:
            hard = min(1.0, (cg - self._min_cg) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cg": cg,
                "delta": delta,
                "hard": hard,
                "tilt": self._tilt,
                "min_cg": self._min_cg,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
