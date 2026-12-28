"""NR7 narrow-range compression — OHLC only (Futu-safe).

Long when today's high−low range is the narrowest of the last N sessions
(classic NR7), optionally requiring close in the upper half of the bar.
Distinct from vol_contraction (ATR ratio) and range_momentum (expanding ranges).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class Nr7Model(QuantModel):
    """Long-only NR-N narrow-range compression strength."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        lookback_days: int = 7,
        min_bars: int = 10,
        tilt: float = 0.5,
        require_upper_half: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._require_upper_half = require_upper_half

    @property
    def name(self) -> str:
        return "nr7"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days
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
        window = bars[-need:]
        ranges: list[float] = []
        for b in window:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            if h <= 0 or l <= 0 or h < l:
                return Signal(
                    model_name=self.name,
                    ticker=ticker,
                    date=date,
                    value=0.0,
                    metadata={"abstained": True, "reason": "bad_price"},
                )
            ranges.append(h - l)
        last = window[-1]
        h = float(getattr(last, "high", last.close) or last.close)
        l = float(getattr(last, "low", last.close) or last.close)
        c = float(last.close)
        span = h - l
        is_nr = ranges[-1] <= min(ranges) + 1e-12
        upper_half = True if span <= 1e-12 else (c >= l + 0.5 * span)
        ok = is_nr and ((not self._require_upper_half) or upper_half)
        hard = 1.0 if ok else 0.0
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "is_nr": is_nr,
                "upper_half": upper_half,
                "range": ranges[-1],
                "hard": hard,
                "tilt": self._tilt,
                "lookback_days": self._lookback_days,
                "require_upper_half": self._require_upper_half,
            },
        )
