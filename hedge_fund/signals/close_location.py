"""Close-location value (CLV) trend — OHLC only (Futu-safe).

Daily CLV = ((close - low) - (high - close)) / (high - low), in [-1, 1].
Averaged over the lookback, positive CLV means closes have been near the
highs (buying pressure). Distinct from residual/absolute momentum and from
Donchian proximity (path-of-close vs channel high).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel

_CLV_TILT = 0.5


class CloseLocationModel(QuantModel):
    """Long-only average close-location value over a lookback."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 15,
        tilt: float = _CLV_TILT,
        require_up: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._require_up = require_up

    @property
    def name(self) -> str:
        return "close_location"

    @staticmethod
    def _bar_clv(high: float, low: float, close: float) -> float | None:
        if high <= 0 or low <= 0 or close <= 0:
            return None
        span = high - low
        if span <= 1e-12:
            return 0.0
        return ((close - low) - (high - close)) / span

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        start = (
            date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 3)
        ).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, self._lookback_days):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        window = bars[-self._lookback_days :]
        clvs: list[float] = []
        for b in window:
            high = float(getattr(b, "high", b.close) or b.close)
            low = float(getattr(b, "low", b.close) or b.close)
            clv = self._bar_clv(high, low, float(b.close))
            if clv is None:
                return Signal(
                    model_name=self.name,
                    ticker=ticker,
                    date=date,
                    value=0.0,
                    metadata={"abstained": True, "reason": "bad_price"},
                )
            clvs.append(clv)
        avg = sum(clvs) / len(clvs)
        up_ok = (not self._require_up) or (window[-1].close > window[0].close)
        # Map avg CLV in [-1, 1] → hard in [0, 1] for long-only; require avg>0.
        hard = 0.0 if (not up_ok or avg <= 0.0) else min(1.0, avg)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "avg_clv": avg,
                "hard": hard,
                "tilt": self._tilt,
                "require_up": self._require_up,
                "up_ok": up_ok,
                "bars": len(clvs),
            },
        )
