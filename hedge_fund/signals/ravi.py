"""RAVI (Range Action Verification Index) — OHLC-only (Futu-safe).

|SMA_fast − SMA_slow| / SMA_slow. Long when RAVI clears a floor *and*
fast SMA is above slow (uptrend). Distinct from ema_spread, efficiency_ratio,
and atr_ratio.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _sma(vals: list[float], period: int) -> float | None:
    if len(vals) < period or period < 1:
        return None
    window = vals[-period:]
    return sum(window) / period


def _ravi(closes: list[float], fast: int, slow: int) -> tuple[float, float] | None:
    if slow <= fast or len(closes) < slow:
        return None
    sf = _sma(closes, fast)
    ss = _sma(closes, slow)
    if sf is None or ss is None or ss <= 0:
        return None
    return abs(sf - ss) / ss, sf - ss


class RaviModel(QuantModel):
    """Long-only RAVI trend strength."""

    investment_approach = "long_only"
    horizon_days = 65

    def __init__(
        self,
        *,
        fast: int = 7,
        slow: int = 65,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_ravi: float = 0.01,
        scale: float = 0.05,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast < 2 or slow <= fast:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast = fast
        self._slow = slow
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_ravi = min_ravi
        self._scale = scale

    @property
    def name(self) -> str:
        return "ravi"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow + 5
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
        out = _ravi(closes, self._fast, self._slow)
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ravi_undefined"},
            )
        ravi, signed = out
        if signed <= 0 or ravi < self._min_ravi:
            hard = 0.0
        else:
            hard = min(1.0, (ravi - self._min_ravi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ravi": ravi,
                "signed": signed,
                "hard": hard,
                "tilt": self._tilt,
                "min_ravi": self._min_ravi,
                "scale": self._scale,
                "fast": self._fast,
                "slow": self._slow,
            },
        )
