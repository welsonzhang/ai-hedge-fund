"""Historical-volatility rank — OHLC only (Futu-safe).

Compute trailing realized vol, then its percentile rank over a longer
window. Long when HV rank is *below* a ceiling (vol compression), distinct
from vol_contraction (ATR ratio) and atr_ratio (level).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log, sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class HvRankModel(QuantModel):
    """Long-only low historical-vol-rank strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        vol_days: int = 20,
        rank_days: int = 60,
        min_bars: int = 80,
        tilt: float = 0.5,
        max_rank: float = 0.3,
        scale: float = 0.3,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if vol_days < 2 or rank_days < vol_days:
            raise ValueError("need 2 <= vol_days <= rank_days")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._vol_days = vol_days
        self._rank_days = rank_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_rank = max_rank
        self._scale = scale

    @property
    def name(self) -> str:
        return "hv_rank"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._vol_days + self._rank_days + 5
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
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        rets = [log(closes[i] / closes[i - 1]) for i in range(1, len(closes))]
        if len(rets) < self._vol_days + self._rank_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_rets"},
            )

        def _hv(window: list[float]) -> float:
            mu = sum(window) / len(window)
            var = sum((r - mu) ** 2 for r in window) / max(1, len(window) - 1)
            return sqrt(max(0.0, var))

        hv_series = [
            _hv(rets[i - self._vol_days : i])
            for i in range(self._vol_days, len(rets) + 1)
        ]
        if len(hv_series) < self._rank_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_hv"},
            )
        window = hv_series[-self._rank_days :]
        cur = window[-1]
        rank = sum(1 for v in window if v <= cur) / len(window)
        if rank > self._max_rank:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_rank - rank) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "hv": cur,
                "rank": rank,
                "hard": hard,
                "tilt": self._tilt,
                "max_rank": self._max_rank,
                "scale": self._scale,
                "vol_days": self._vol_days,
                "rank_days": self._rank_days,
            },
        )
