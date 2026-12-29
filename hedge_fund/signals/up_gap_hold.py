"""Up-gap hold — OHLC-only (Futu-safe).

Among lookback days with open > prior close, mean(close/prior_close - 1).
Long when held up-gaps show positive follow-through. Distinct from
overnight_gap (single bar), gap_momentum (cum gaps), overnight_drift,
and gap_fade.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class UpGapHoldModel(QuantModel):
    """Long when up-gaps tend to hold through the close."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 42,
        min_bars: int = 50,
        tilt: float = 0.5,
        min_hold: float = 0.005,
        scale: float = 0.02,
        min_gaps: int = 5,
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
        self._min_hold = min_hold
        self._scale = scale
        self._min_gaps = min_gaps

    @property
    def name(self) -> str:
        return "up_gap_hold"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 10
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need + 1):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        window = bars[-(self._lookback_days + 1) :]
        holds: list[float] = []
        for i in range(1, len(window)):
            prev_c = float(window[i - 1].close)
            o = float(getattr(window[i], "open", window[i].close) or window[i].close)
            c = float(window[i].close)
            if prev_c <= 0 or o <= 0 or c <= 0:
                continue
            if o <= prev_c:
                continue
            holds.append(c / prev_c - 1.0)
        if len(holds) < self._min_gaps:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "few_up_gaps", "n_gaps": len(holds)},
            )
        mean_hold = sum(holds) / len(holds)
        if mean_hold <= self._min_hold:
            hard = 0.0
        else:
            hard = min(1.0, (mean_hold - self._min_hold) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "mean_hold": mean_hold,
                "n_gaps": len(holds),
                "hard": hard,
                "tilt": self._tilt,
                "min_hold": self._min_hold,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
