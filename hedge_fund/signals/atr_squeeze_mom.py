"""ATR squeeze momentum — OHLC-only (Futu-safe).

Long when short ATR% is below long ATR% (contraction) AND lookback
return is positive. Distinct from vol_contraction (single-bar TR/ATR),
mom_atr, range_expansion, and vol_ratio.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _atr_pct(bars, window: int) -> float:
    if len(bars) < window + 1:
        return 0.0
    trs = []
    for i in range(-window, 0):
        h = float(bars[i].high)
        l = float(bars[i].low)
        prev = float(bars[i - 1].close)
        tr = max(h - l, abs(h - prev), abs(l - prev))
        trs.append(tr)
    close = float(bars[-1].close)
    if close <= 0:
        return 0.0
    return (sum(trs) / len(trs)) / close


class AtrSqueezeMomModel(QuantModel):
    """Long when multi-window ATR contracts into a positive trend."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        short_atr: int = 10,
        long_atr: int = 40,
        min_bars: int = 55,
        tilt: float = 0.5,
        max_ratio: float = 0.85,
        min_ret: float = 0.02,
        scale: float = 0.25,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 10:
            raise ValueError("lookback_days must be >= 10")
        if short_atr < 3 or long_atr <= short_atr:
            raise ValueError("need long_atr > short_atr >= 3")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._short_atr = short_atr
        self._long_atr = long_atr
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_ratio = max_ratio
        self._min_ret = min_ret
        self._scale = scale

    @property
    def name(self) -> str:
        return "atr_squeeze_mom"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._lookback_days, self._long_atr) + 10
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
        short = _atr_pct(bars, self._short_atr)
        long = _atr_pct(bars, self._long_atr)
        if long <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_long_atr"},
            )
        ratio = short / long
        c0 = float(bars[-(self._lookback_days + 1)].close)
        c1 = float(bars[-1].close)
        if c0 <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        ret = c1 / c0 - 1.0
        if ret <= self._min_ret or ratio >= self._max_ratio:
            hard = 0.0
        else:
            ret_part = min(1.0, (ret - self._min_ret) / self._scale)
            vol_part = min(1.0, (self._max_ratio - ratio) / max(self._max_ratio, 1e-9))
            hard = min(1.0, 0.55 * ret_part + 0.45 * vol_part)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ratio": ratio,
                "short_atr": short,
                "long_atr": long,
                "ret": ret,
                "hard": hard,
                "tilt": self._tilt,
                "max_ratio": self._max_ratio,
                "min_ret": self._min_ret,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
