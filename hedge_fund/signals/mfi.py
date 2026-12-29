"""Money Flow Index — OHLC+volume only (Futu-safe).

MFI is RSI on typical-price × volume. Long when MFI is *below* a ceiling
(oversold money-flow bounce). Distinct from rsi_osc (close-only), cmf
(CLV×volume sum), and stochastic (range position).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class MfiModel(QuantModel):
    """Long-only MFI oversold strength."""

    investment_approach = "long_only"
    horizon_days = 10

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 20,
        tilt: float = 0.5,
        max_mfi: float = 30.0,
        scale: float = 30.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if not 0.0 < max_mfi < 100.0:
            raise ValueError("max_mfi must be in (0, 100)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_mfi = max_mfi
        self._scale = scale

    @property
    def name(self) -> str:
        return "mfi"

    @staticmethod
    def _typical(bar) -> float | None:
        h = float(getattr(bar, "high", bar.close) or bar.close)
        l = float(getattr(bar, "low", bar.close) or bar.close)
        c = float(bar.close)
        if h <= 0 or l <= 0 or c <= 0:
            return None
        return (h + l + c) / 3.0

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 2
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
        window = bars[-(self._lookback_days + 1) :]
        pos = 0.0
        neg = 0.0
        prev_tp = self._typical(window[0])
        if prev_tp is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        for b in window[1:]:
            tp = self._typical(b)
            vol = float(getattr(b, "volume", 0) or 0)
            if tp is None or vol < 0:
                continue
            rmf = tp * vol
            if tp > prev_tp:
                pos += rmf
            elif tp < prev_tp:
                neg += rmf
            prev_tp = tp
        if neg <= 1e-18:
            mfi = 100.0
        else:
            mfi = 100.0 - (100.0 / (1.0 + pos / neg))
        if mfi > self._max_mfi:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_mfi - mfi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "mfi": mfi,
                "hard": hard,
                "tilt": self._tilt,
                "max_mfi": self._max_mfi,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
