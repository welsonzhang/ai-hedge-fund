"""Stochastic Momentum Index — OHLC-only (Futu-safe).

SMI = 100 · EMA(EMA(C − mid, d), d) / (0.5 · EMA(EMA(H−L, d), d)). Long when
SMI is *below* a ceiling (oversold vs range midpoint), distinct from
stochastic (%K vs high/low), schaff (MACD-cycle stoch), and demarker.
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


class SmiModel(QuantModel):
    """Long-only Stochastic Momentum Index oversold."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        smooth_days: int = 5,
        min_bars: int = 50,
        tilt: float = 0.5,
        max_smi: float = -20.0,
        scale: float = 40.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2 or smooth_days < 2:
            raise ValueError("lookback/smooth must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._smooth_days = smooth_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_smi = max_smi
        self._scale = scale

    @property
    def name(self) -> str:
        return "smi"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + self._smooth_days * 2 + 5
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
        diffs: list[float] = []
        spans: list[float] = []
        for i in range(self._lookback_days - 1, len(bars)):
            window = bars[i - self._lookback_days + 1 : i + 1]
            hs = [float(getattr(b, "high", b.close) or b.close) for b in window]
            ls = [float(getattr(b, "low", b.close) or b.close) for b in window]
            c = float(bars[i].close)
            hi, lo = max(hs), min(ls)
            mid = 0.5 * (hi + lo)
            diffs.append(c - mid)
            spans.append(hi - lo)
        d1 = _ema(diffs, self._smooth_days)
        d2 = _ema(d1, self._smooth_days)
        s1 = _ema(spans, self._smooth_days)
        s2 = _ema(s1, self._smooth_days)
        if not d2 or not s2 or abs(s2[-1]) < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "smi_undefined"},
            )
        smi = 100.0 * d2[-1] / (0.5 * s2[-1])
        if smi > self._max_smi:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_smi - smi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "smi": smi,
                "hard": hard,
                "tilt": self._tilt,
                "max_smi": self._max_smi,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "smooth_days": self._smooth_days,
            },
        )
