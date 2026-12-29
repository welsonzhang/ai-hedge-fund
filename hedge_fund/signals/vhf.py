"""Vertical Horizontal Filter — OHLC-only (Futu-safe).

Adam White VHF: net price move over lookback divided by sum of absolute
bar-to-bar moves. High VHF = trending. Long when net move is *up* and
VHF clears a floor — distinct from efficiency_ratio, choppiness, and
stiffness.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _vhf(closes: list[float], lookback: int) -> tuple[float, float] | None:
    if lookback < 2 or len(closes) < lookback + 1:
        return None
    window = closes[-(lookback + 1) :]
    net = window[-1] - window[0]
    path = sum(abs(window[i] - window[i - 1]) for i in range(1, len(window)))
    if path <= 0:
        return None
    return abs(net) / path, net


class VhfModel(QuantModel):
    """Long-only Vertical Horizontal Filter strength."""

    investment_approach = "long_only"
    horizon_days = 28

    def __init__(
        self,
        *,
        lookback_days: int = 28,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_vhf: float = 0.3,
        scale: float = 0.3,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_vhf = min_vhf
        self._scale = scale

    @property
    def name(self) -> str:
        return "vhf"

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
        out = _vhf(closes, self._lookback_days)
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "vhf_undefined"},
            )
        vhf, net = out
        if net <= 0 or vhf < self._min_vhf:
            hard = 0.0
        else:
            hard = min(1.0, (vhf - self._min_vhf) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "vhf": vhf,
                "net": net,
                "hard": hard,
                "tilt": self._tilt,
                "min_vhf": self._min_vhf,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
