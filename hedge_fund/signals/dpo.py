"""Detrended Price Oscillator — OHLC only (Futu-safe).

DPO = close − SMA(close) shifted back by lookback/2 + 1 bars.
Long when DPO is *below* a ceiling (price below the lagged trend —
mean-reversion washout), distinct from sma_distance (unshifted) and
bollinger_z (z-score of close vs SMA±std).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class DpoModel(QuantModel):
    """Long-only DPO oversold (negative) strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        max_dpo: float = 0.0,
        scale: float = 0.05,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 4:
            raise ValueError("lookback_days must be >= 4")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_dpo = max_dpo
        self._scale = scale

    @property
    def name(self) -> str:
        return "dpo"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        shift = self._lookback_days // 2 + 1
        need = self._lookback_days + shift + 2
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
        # SMA ending at shift bars ago.
        end = len(closes) - 1 - shift
        start_i = end - self._lookback_days + 1
        if start_i < 0 or end < 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "window"},
            )
        sma = sum(closes[start_i : end + 1]) / self._lookback_days
        if sma <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "flat_sma"},
            )
        dpo = (closes[-1] - sma) / sma
        if dpo > self._max_dpo:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_dpo - dpo) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "dpo": dpo,
                "sma": sma,
                "hard": hard,
                "tilt": self._tilt,
                "max_dpo": self._max_dpo,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "shift": shift,
            },
        )
