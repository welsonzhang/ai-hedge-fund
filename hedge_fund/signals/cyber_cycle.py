"""Ehlers Cyber Cycle — OHLC-only (Futu-safe).

Smooth closes with a 2-pole high-pass + 1-pole smoother; long when cycle
value is *below* a ceiling (washout), distinct from DPO, fisher, laguerre,
and cog.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _cyber_cycle(closes: list[float], alpha: float) -> float | None:
    if len(closes) < 8:
        return None
    # Smooth = (close + 2*prev + 2*prev2 + prev3) / 6
    smooth: list[float] = []
    for i, c in enumerate(closes):
        if i < 3:
            smooth.append(c)
        else:
            smooth.append((c + 2 * closes[i - 1] + 2 * closes[i - 2] + closes[i - 3]) / 6.0)
    cycle = [0.0] * len(smooth)
    a = alpha
    for i in range(len(smooth)):
        if i < 2:
            cycle[i] = (smooth[i] - smooth[i - 1]) if i >= 1 else 0.0
        else:
            cycle[i] = (
                (1.0 - 0.5 * a) ** 2 * (smooth[i] - 2.0 * smooth[i - 1] + smooth[i - 2])
                + 2.0 * (1.0 - a) * cycle[i - 1]
                - (1.0 - a) ** 2 * cycle[i - 2]
            )
    return cycle[-1]


class CyberCycleModel(QuantModel):
    """Long-only Cyber Cycle oversold."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        alpha: float = 0.07,
        min_bars: int = 40,
        tilt: float = 0.5,
        max_cycle: float = 0.0,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if not 0.0 < alpha < 1.0:
            raise ValueError("alpha must be in (0, 1)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._alpha = alpha
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_cycle = max_cycle
        self._scale = scale

    @property
    def name(self) -> str:
        return "cyber_cycle"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._min_bars + 10
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        closes = [float(b.close) for b in bars]
        # Normalize cycle by price so scale is unitless-ish
        px = closes[-1]
        raw = _cyber_cycle(closes, self._alpha)
        if raw is None or px < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "cycle_undefined"},
            )
        cyc = 100.0 * raw / px
        if cyc > self._max_cycle:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_cycle - cyc) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cycle": cyc,
                "hard": hard,
                "tilt": self._tilt,
                "max_cycle": self._max_cycle,
                "scale": self._scale,
                "alpha": self._alpha,
            },
        )
