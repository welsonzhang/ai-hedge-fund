"""Simple price momentum alpha — works with a prices-only data client (Futu)."""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel
from hedge_fund.signals.residual_momentum import ResidualMomentumModel

# Blend pure hard-winner (1.0) with equal-weight floor (0.0). RSI: α=0.5 fixes
# 2025 underperformance vs SPY without giving up the 5y excess on us20.
_MOMENTUM_TILT = 0.5


class MomentumModel(QuantModel):
    """Long-only momentum with an equal-weight floor (no short book).

    Uses only ``get_prices`` so it runs against Futu OpenD without FD keys.
    Hard-winner tilt (positive lookback only) is blended with a constant floor
    so the book does not abandon broad exposure when momentum flips — the
    failure mode behind the 2025 walk-forward miss vs SPY.

    Optional ``halflife_days`` switches the lookback return to an exponentially
    weighted sum of daily returns (same helper as residual_momentum).
    """

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 120,
        min_bars: int = 40,
        tilt: float = _MOMENTUM_TILT,
        halflife_days: float | None = None,
        scale: float = 0.20,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if halflife_days is not None and halflife_days <= 0:
            raise ValueError("halflife_days must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._halflife_days = halflife_days
        self._scale = scale

    @property
    def name(self) -> str:
        return "momentum"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        start = (date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 2)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        window = bars[-self._lookback_days :]
        ret = ResidualMomentumModel._window_return(
            [b.close for b in window], halflife_days=self._halflife_days
        )
        if ret is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        # Hard winner in [0, 1]; blend with EW floor (1 - tilt).
        hard = 0.0 if ret <= 0 else min(1.0, ret / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "lookback_return": ret,
                "bars": len(window),
                "hard": hard,
                "tilt": self._tilt,
                "halflife_days": self._halflife_days,
                "scale": self._scale,
            },
        )
