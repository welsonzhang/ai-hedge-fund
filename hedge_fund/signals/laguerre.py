"""Laguerre RSI — OHLC-only (Futu-safe).

Four-pole Laguerre filter on closes → RSI-like L0…L3 ratio. Long when
Laguerre RSI is *below* a ceiling (smooth washout), distinct from rsi_osc,
stoch_rsi, fisher, and connors_rsi.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _laguerre_rsi(closes: list[float], gamma: float) -> float | None:
    if len(closes) < 10:
        return None
    l0 = l1 = l2 = l3 = closes[0]
    for price in closes[1:]:
        prev0, prev1, prev2, prev3 = l0, l1, l2, l3
        l0 = (1.0 - gamma) * price + gamma * prev0
        l1 = -gamma * l0 + prev0 + gamma * prev1
        l2 = -gamma * l1 + prev1 + gamma * prev2
        l3 = -gamma * l2 + prev2 + gamma * prev3
    cu = cd = 0.0
    if l0 >= l1:
        cu += l0 - l1
    else:
        cd += l1 - l0
    if l1 >= l2:
        cu += l1 - l2
    else:
        cd += l2 - l1
    if l2 >= l3:
        cu += l2 - l3
    else:
        cd += l3 - l2
    denom = cu + cd
    if denom < 1e-12:
        return 50.0
    return 100.0 * cu / denom


class LaguerreModel(QuantModel):
    """Long-only Laguerre RSI oversold."""

    investment_approach = "long_only"
    horizon_days = 14

    def __init__(
        self,
        *,
        gamma: float = 0.5,
        min_bars: int = 40,
        tilt: float = 0.5,
        max_lrsi: float = 20.0,
        scale: float = 20.0,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if not 0.0 < gamma < 1.0:
            raise ValueError("gamma must be in (0, 1)")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._gamma = gamma
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_lrsi = max_lrsi
        self._scale = scale

    @property
    def name(self) -> str:
        return "laguerre"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._min_bars + 10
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
        closes = [float(b.close) for b in bars]
        lrsi = _laguerre_rsi(closes, self._gamma)
        if lrsi is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "lrsi_undefined"},
            )
        if lrsi > self._max_lrsi:
            hard = 0.0
        else:
            hard = min(1.0, (self._max_lrsi - lrsi) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "lrsi": lrsi,
                "hard": hard,
                "tilt": self._tilt,
                "max_lrsi": self._max_lrsi,
                "scale": self._scale,
                "gamma": self._gamma,
            },
        )
