"""True Strength Index — OHLC-only (Futu-safe).

TSI = 100 · EMA(EMA(ΔC, r), s) / EMA(EMA(|ΔC|, r), s). Long when TSI is
*above* a floor (double-smoothed momentum), distinct from CMO (raw up/down),
MACD hist, and ROC.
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


class TsiModel(QuantModel):
    """Long-only True Strength Index strength."""

    investment_approach = "long_only"
    horizon_days = 25

    def __init__(
        self,
        *,
        long_days: int = 25,
        short_days: int = 13,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_tsi: float = 0.0,
        scale: float = 25.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if long_days < 2 or short_days < 2:
            raise ValueError("ema spans must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._long_days = long_days
        self._short_days = short_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_tsi = min_tsi
        self._scale = scale

    @property
    def name(self) -> str:
        return "tsi"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._long_days + self._short_days + 10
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
        deltas = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
        abs_d = [abs(d) for d in deltas]
        pc1 = _ema(deltas, self._long_days)
        pc2 = _ema(pc1, self._short_days)
        apc1 = _ema(abs_d, self._long_days)
        apc2 = _ema(apc1, self._short_days)
        if not pc2 or not apc2 or abs(apc2[-1]) < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "tsi_undefined"},
            )
        tsi = 100.0 * pc2[-1] / apc2[-1]
        if tsi < self._min_tsi:
            hard = 0.0
        else:
            hard = min(1.0, (tsi - self._min_tsi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "tsi": tsi,
                "hard": hard,
                "tilt": self._tilt,
                "min_tsi": self._min_tsi,
                "scale": self._scale,
                "long_days": self._long_days,
                "short_days": self._short_days,
            },
        )
