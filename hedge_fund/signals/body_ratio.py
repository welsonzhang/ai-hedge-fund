"""Candle body ratio — OHLC only (Futu-safe).

Conviction rises with |close−open| / (high−low) on up-closes (decisive bullish
candles). Distinct from CLV (close location in range) and overnight_gap
(open vs prior close).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class BodyRatioModel(QuantModel):
    """Long-only up-candle body / range strength."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        lookback_days: int = 5,
        min_bars: int = 5,
        tilt: float = 0.5,
        min_body: float = 0.3,
        require_up: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 1:
            raise ValueError("lookback_days must be >= 1")
        if not 0.0 <= min_body < 1.0:
            raise ValueError("min_body must be in [0, 1)")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_body = min_body
        self._require_up = require_up

    @property
    def name(self) -> str:
        return "body_ratio"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 4)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        ratios: list[float] = []
        ups = 0
        for b in bars[-need:]:
            o = float(getattr(b, "open", b.close) or b.close)
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            if o <= 0 or h <= 0 or l <= 0 or c <= 0 or h < l:
                continue
            span = h - l
            body = abs(c - o) / span if span > 1e-12 else 0.0
            ratios.append(body)
            if c >= o:
                ups += 1
        if not ratios:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        avg = sum(ratios) / len(ratios)
        up_frac = ups / len(ratios)
        if self._require_up and up_frac < 0.5:
            hard = 0.0
        elif avg < self._min_body:
            hard = 0.0
        else:
            hard = min(1.0, (avg - self._min_body) / max(1e-9, 1.0 - self._min_body))
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "avg_body": avg,
                "up_frac": up_frac,
                "hard": hard,
                "tilt": self._tilt,
                "min_body": self._min_body,
            },
        )
