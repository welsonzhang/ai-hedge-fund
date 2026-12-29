"""Ultimate Oscillator — OHLC only (Futu-safe).

UO blends 7/14/28 buying-pressure ratios. Long when UO is *below* a ceiling
(oversold multi-horizon pressure), distinct from stochastic (single-range %K)
and RSI (close-only Wilder).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class UltimateOscModel(QuantModel):
    """Long-only Ultimate Oscillator oversold strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        short_days: int = 7,
        mid_days: int = 14,
        long_days: int = 28,
        min_bars: int = 40,
        tilt: float = 0.5,
        max_uo: float = 30.0,
        scale: float = 30.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if not (2 <= short_days < mid_days < long_days):
            raise ValueError("need 2 <= short < mid < long")
        if not 0.0 < max_uo < 100.0:
            raise ValueError("max_uo must be in (0, 100)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._short_days = short_days
        self._mid_days = mid_days
        self._long_days = long_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_uo = max_uo
        self._scale = scale

    @property
    def name(self) -> str:
        return "ultimate_osc"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._long_days + 2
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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        if any(c <= 0 or h <= 0 or l <= 0 for c, h, l in zip(closes, highs, lows)):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        bps: list[float] = []
        trs: list[float] = []
        for i in range(1, len(bars)):
            prev_c = closes[i - 1]
            bp = closes[i] - min(lows[i], prev_c)
            tr = max(highs[i], prev_c) - min(lows[i], prev_c)
            bps.append(bp)
            trs.append(max(tr, 1e-12))

        def _avg(n: int) -> float:
            bb = sum(bps[-n:])
            tt = sum(trs[-n:])
            return bb / tt if tt > 0 else 0.0

        if len(bps) < self._long_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bp"},
            )
        a1 = _avg(self._short_days)
        a2 = _avg(self._mid_days)
        a3 = _avg(self._long_days)
        uo = 100.0 * (4.0 * a1 + 2.0 * a2 + a3) / 7.0
        if uo > self._max_uo:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_uo - uo) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "uo": uo,
                "hard": hard,
                "tilt": self._tilt,
                "max_uo": self._max_uo,
                "scale": self._scale,
                "short_days": self._short_days,
                "mid_days": self._mid_days,
                "long_days": self._long_days,
            },
        )
