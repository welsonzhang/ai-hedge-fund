"""Parabolic SAR — OHLC only (Futu-safe).

Classic Wilder PSAR trail. Long when close is *above* SAR by at least a
fraction of price (bullish trail intact), distinct from supertrend (ATR
bands) and donchian (channel break).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class PsarModel(QuantModel):
    """Long-only Parabolic SAR trail strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        af_start: float = 0.02,
        af_step: float = 0.02,
        af_max: float = 0.2,
        min_bars: int = 30,
        tilt: float = 0.5,
        min_gap: float = 0.0,
        scale: float = 0.05,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if af_start <= 0 or af_step <= 0 or af_max < af_start:
            raise ValueError("bad acceleration factors")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._af_start = af_start
        self._af_step = af_step
        self._af_max = af_max
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_gap = min_gap
        self._scale = scale

    @property
    def name(self) -> str:
        return "psar"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._min_bars + 5
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        closes = [float(b.close) for b in bars]
        if any(x <= 0 for x in highs + lows + closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        # Seed: assume uptrend from first bar.
        bull = True
        af = self._af_start
        ep = highs[0]
        sar = lows[0]
        for i in range(1, len(bars)):
            prev_sar = sar
            if bull:
                sar = prev_sar + af * (ep - prev_sar)
                sar = min(sar, lows[i - 1], lows[i - 2] if i >= 2 else lows[i - 1])
                if lows[i] < sar:
                    bull = False
                    sar = ep
                    ep = lows[i]
                    af = self._af_start
                else:
                    if highs[i] > ep:
                        ep = highs[i]
                        af = min(self._af_max, af + self._af_step)
            else:
                sar = prev_sar + af * (ep - prev_sar)
                sar = max(sar, highs[i - 1], highs[i - 2] if i >= 2 else highs[i - 1])
                if highs[i] > sar:
                    bull = True
                    sar = ep
                    ep = highs[i]
                    af = self._af_start
                else:
                    if lows[i] < ep:
                        ep = lows[i]
                        af = min(self._af_max, af + self._af_step)
        close = closes[-1]
        if not bull or close <= 1e-12:
            hard = 0.0
            gap = 0.0
        else:
            gap = (close - sar) / close
            if gap < self._min_gap:
                hard = 0.0
            else:
                hard = min(1.0, (gap - self._min_gap) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "sar": sar,
                "bull": bull,
                "gap": gap,
                "hard": hard,
                "tilt": self._tilt,
                "min_gap": self._min_gap,
                "scale": self._scale,
            },
        )
