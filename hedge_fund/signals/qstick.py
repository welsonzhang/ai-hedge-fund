"""QStick — OHLC only (Futu-safe).

QStick = SMA(close − open). Long when QStick is *below* a ceiling (sellers
have dominated recent bars — mean-reversion washout), distinct from BOP
(normalized by range) and body_ratio (unsigned body share).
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


class QstickModel(QuantModel):
    """Long-only QStick oversold strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 10,
        min_bars: int = 15,
        tilt: float = 0.5,
        max_qstick: float = 0.0,
        scale: float = 2.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_qstick = max_qstick
        self._scale = scale

    @property
    def name(self) -> str:
        return "qstick"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 5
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
        diffs = []
        for b in bars:
            o = float(getattr(b, "open", b.close) or b.close)
            c = float(b.close)
            if o <= 0 or c <= 0:
                continue
            diffs.append(c - o)
        if len(diffs) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_diffs"},
            )
        qstick = _sma(diffs, self._lookback_days)
        # Normalize by recent close so scale is dimensionless across tickers.
        ref = float(bars[-1].close)
        q_norm = qstick / ref * 100.0 if ref > 1e-12 else 0.0
        if q_norm > self._max_qstick:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_qstick - q_norm) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "qstick": qstick,
                "q_norm": q_norm,
                "hard": hard,
                "tilt": self._tilt,
                "max_qstick": self._max_qstick,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
