"""TRIX — OHLC only (Futu-safe).

TRIX = percent rate-of-change of a triple-smoothed EMA of close.
Long when TRIX is *above* a floor (persistent uptrend momentum),
distinct from ema_spread (single fast/slow gap) and MACD hist (signal lag).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(values: list[float], span: int) -> list[float]:
    alpha = 2.0 / (span + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


class TrixModel(QuantModel):
    """Long-only positive TRIX strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 15,
        min_bars: int = 50,
        tilt: float = 0.5,
        min_trix: float = 0.0,
        scale: float = 0.005,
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
        self._min_trix = min_trix
        self._scale = scale

    @property
    def name(self) -> str:
        return "trix"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days * 3 + 5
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
        e1 = _ema(closes, self._lookback_days)
        e2 = _ema(e1, self._lookback_days)
        e3 = _ema(e2, self._lookback_days)
        if e3[-2] <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_ema"},
            )
        trix = (e3[-1] - e3[-2]) / e3[-2]
        if trix < self._min_trix:
            hard = 0.0
        else:
            hard = min(1.0, (trix - self._min_trix) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "trix": trix,
                "hard": hard,
                "tilt": self._tilt,
                "min_trix": self._min_trix,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
