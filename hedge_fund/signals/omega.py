"""Omega ratio — OHLC-only (Futu-safe).

Omega = sum(positive rets) / abs(sum(negative rets)). Long when Omega
exceeds a floor. Distinct from sortino, residual_sharpe, and ulcer.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _rets(closes: list[float]) -> list[float]:
    out = []
    for i in range(1, len(closes)):
        if closes[i - 1] > 0:
            out.append(closes[i] / closes[i - 1] - 1.0)
        else:
            out.append(0.0)
    return out


def _omega(rets: list[float]) -> float | None:
    if len(rets) < 10:
        return None
    gains = sum(r for r in rets if r > 0)
    losses = sum(r for r in rets if r < 0)
    if losses >= 0:  # no losses
        return 10.0 if gains > 0 else None
    return gains / abs(losses)


class OmegaModel(QuantModel):
    """Long-only high Omega strength."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_omega: float = 1.2,
        scale: float = 1.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 10:
            raise ValueError("lookback_days must be >= 10")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_omega = min_omega
        self._scale = scale

    @property
    def name(self) -> str:
        return "omega"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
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
        rets = _rets(closes[-(self._lookback_days + 1) :])
        om = _omega(rets)
        if om is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "omega_undefined"},
            )
        if om <= self._min_omega:
            hard = 0.0
        else:
            hard = min(1.0, (om - self._min_omega) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "omega": om,
                "hard": hard,
                "tilt": self._tilt,
                "min_omega": self._min_omega,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
