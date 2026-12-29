"""Connors RSI — OHLC-only (Futu-safe).

CRSI = (RSI(price,3) + RSI(streak,2) + PercentRank(ROC1,100)) / 3. Long when
CRSI is *below* a ceiling (short-term washout), distinct from rsi_osc,
stoch_rsi, and fisher.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _rsi(closes: list[float], period: int) -> float | None:
    if len(closes) < period + 1:
        return None
    gains = losses = 0.0
    for i in range(-period, 0):
        d = closes[i] - closes[i - 1]
        if d >= 0:
            gains += d
        else:
            losses -= d
    avg_g = gains / period
    avg_l = losses / period
    if avg_l < 1e-12:
        return 100.0 if avg_g > 0 else 50.0
    rs = avg_g / avg_l
    return 100.0 - 100.0 / (1.0 + rs)


def _streak(closes: list[float]) -> list[float]:
    out = [0.0]
    for i in range(1, len(closes)):
        if closes[i] > closes[i - 1]:
            out.append(out[-1] + 1.0 if out[-1] > 0 else 1.0)
        elif closes[i] < closes[i - 1]:
            out.append(out[-1] - 1.0 if out[-1] < 0 else -1.0)
        else:
            out.append(0.0)
    return out


def _percent_rank(vals: list[float], lookback: int) -> float | None:
    if len(vals) < lookback:
        return None
    window = vals[-lookback:]
    last = window[-1]
    below = sum(1 for v in window if v < last)
    return 100.0 * below / (lookback - 1) if lookback > 1 else 50.0


class ConnorsRsiModel(QuantModel):
    """Long-only Connors RSI oversold."""

    investment_approach = "long_only"
    horizon_days = 5

    def __init__(
        self,
        *,
        rsi_days: int = 3,
        streak_rsi_days: int = 2,
        rank_days: int = 100,
        min_bars: int = 120,
        tilt: float = 0.5,
        max_crsi: float = 20.0,
        scale: float = 20.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if rsi_days < 2 or streak_rsi_days < 2 or rank_days < 5:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._rsi_days = rsi_days
        self._streak_rsi_days = streak_rsi_days
        self._rank_days = rank_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_crsi = max_crsi
        self._scale = scale

    @property
    def name(self) -> str:
        return "connors_rsi"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._rank_days + 20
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
        r1 = _rsi(closes, self._rsi_days)
        streaks = _streak(closes)
        r2 = _rsi(streaks, self._streak_rsi_days)
        roc1 = [0.0] + [
            (closes[i] - closes[i - 1]) / closes[i - 1] * 100.0 if closes[i - 1] else 0.0
            for i in range(1, len(closes))
        ]
        pr = _percent_rank(roc1, self._rank_days)
        if r1 is None or r2 is None or pr is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "crsi_undefined"},
            )
        crsi = (r1 + r2 + pr) / 3.0
        if crsi > self._max_crsi:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_crsi - crsi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "crsi": crsi,
                "rsi": r1,
                "streak_rsi": r2,
                "pct_rank": pr,
                "hard": hard,
                "tilt": self._tilt,
                "max_crsi": self._max_crsi,
                "scale": self._scale,
            },
        )
