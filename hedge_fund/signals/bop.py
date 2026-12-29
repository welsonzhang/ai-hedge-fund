"""Balance of Power — OHLC only (Futu-safe).

BOP = (close − open) / (high − low), optionally SMA-smoothed. Long when
smoothed BOP is *above* a floor (buyers dominating the bar range), distinct
from body_ratio (unsigned body share) and CLV (close location in range).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _sma(values: list[float], span: int) -> float:
    window = values[-span:]
    return sum(window) / len(window)


class BopModel(QuantModel):
    """Long-only Balance of Power strength."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        smooth_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        min_bop: float = 0.0,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if smooth_days < 1:
            raise ValueError("smooth_days must be >= 1")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._smooth_days = smooth_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_bop = min_bop
        self._scale = scale

    @property
    def name(self) -> str:
        return "bop"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._smooth_days + 5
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
        raw: list[float] = []
        for b in bars:
            o = float(getattr(b, "open", b.close) or b.close)
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            span = h - l
            if span <= 1e-12:
                continue
            raw.append((c - o) / span)
        if len(raw) < self._smooth_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_bop"},
            )
        bop = _sma(raw, self._smooth_days)
        if bop < self._min_bop:
            hard = 0.0
        else:
            hard = min(1.0, (bop - self._min_bop) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "bop": bop,
                "hard": hard,
                "tilt": self._tilt,
                "min_bop": self._min_bop,
                "scale": self._scale,
                "smooth_days": self._smooth_days,
            },
        )
