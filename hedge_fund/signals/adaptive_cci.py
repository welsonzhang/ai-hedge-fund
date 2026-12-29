"""Adaptive CCI (trend) — OHLC-only (Futu-safe).

CCI lookback shrinks when Efficiency Ratio is high (trending). Long when
adaptive CCI is *above* a floor — opposite of the oversold `cci` sleeve,
distinct from bollinger_z and stochastic.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _er(closes: list[float], period: int) -> float | None:
    if period < 2 or len(closes) < period + 1:
        return None
    window = closes[-(period + 1) :]
    net = abs(window[-1] - window[0])
    path = sum(abs(window[i] - window[i - 1]) for i in range(1, len(window)))
    if path <= 0:
        return None
    return net / path


def _cci(typs: list[float]) -> float | None:
    if len(typs) < 2:
        return None
    sma = sum(typs) / len(typs)
    mad = sum(abs(v - sma) for v in typs) / len(typs)
    if mad <= 1e-18:
        return 0.0
    return (typs[-1] - sma) / (0.015 * mad)


class AdaptiveCciModel(QuantModel):
    """Long-only adaptive CCI trend strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        max_lookback: int = 40,
        min_lookback: int = 10,
        er_period: int = 20,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_cci: float = 50.0,
        scale: float = 100.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if max_lookback <= min_lookback or min_lookback < 2:
            raise ValueError("invalid lookbacks")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._max_lookback = max_lookback
        self._min_lookback = min_lookback
        self._er_period = er_period
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_cci = min_cci
        self._scale = scale

    @property
    def name(self) -> str:
        return "adaptive_cci"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._max_lookback + self._er_period + 5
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
        typs = [
            (float(getattr(b, "high", b.close) or b.close)
             + float(getattr(b, "low", b.close) or b.close)
             + float(b.close))
            / 3.0
            for b in bars
        ]
        er = _er(closes, self._er_period)
        if er is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "er_undefined"},
            )
        # High ER → shorter lookback (react faster in trends)
        span = self._max_lookback - self._min_lookback
        lookback = int(round(self._max_lookback - er * span))
        lookback = max(self._min_lookback, min(self._max_lookback, lookback))
        cci = _cci(typs[-lookback:])
        if cci is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "cci_undefined"},
            )
        if cci < self._min_cci:
            hard = 0.0
        else:
            hard = min(1.0, (cci - self._min_cci) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "cci": cci,
                "er": er,
                "lookback": lookback,
                "hard": hard,
                "tilt": self._tilt,
                "min_cci": self._min_cci,
                "scale": self._scale,
            },
        )
