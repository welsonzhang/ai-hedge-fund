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

    Optional ``confirm_days`` requires a positive lookback return on each of
    the last N as-of windows before hard conviction (same hysteresis idea as
    residual_momentum).

    Optional ``skip_days`` drops the most recent N sessions from formation
    (Jegadeesh–Titman 12–1 style), matching residual_momentum.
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
        confirm_days: int = 1,
        skip_days: int = 0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if halflife_days is not None and halflife_days <= 0:
            raise ValueError("halflife_days must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        if confirm_days < 1:
            raise ValueError("confirm_days must be >= 1")
        if skip_days < 0:
            raise ValueError("skip_days must be >= 0")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._halflife_days = halflife_days
        self._scale = scale
        self._confirm_days = confirm_days
        self._skip_days = skip_days

    @property
    def name(self) -> str:
        return "momentum"

    def _return_ending_at(self, closes: list[float], end_idx: int) -> float | None:
        start = end_idx - self._lookback_days + 1
        if start < 0 or end_idx >= len(closes):
            return None
        return ResidualMomentumModel._window_return(
            closes[start : end_idx + 1], halflife_days=self._halflife_days
        )

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + self._confirm_days + self._skip_days + 5
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        min_needed = self._lookback_days + self._confirm_days + self._skip_days - 1
        if len(bars) < max(self._min_bars, min_needed):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        closes = [b.close for b in bars]
        end_idx = len(closes) - 1 - self._skip_days
        ret = self._return_ending_at(closes, end_idx)
        if ret is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        confirmed = True
        if self._confirm_days > 1:
            for back in range(self._confirm_days):
                r = self._return_ending_at(closes, end_idx - back)
                if r is None or r <= 0.0:
                    confirmed = False
                    break
        # Hard winner in [0, 1]; blend with EW floor (1 - tilt).
        hard = 0.0 if ret <= 0 or not confirmed else min(1.0, ret / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "lookback_return": ret,
                "bars": self._lookback_days,
                "hard": hard,
                "tilt": self._tilt,
                "halflife_days": self._halflife_days,
                "scale": self._scale,
                "confirm_days": self._confirm_days,
                "skip_days": self._skip_days,
                "confirmed": confirmed,
            },
        )
