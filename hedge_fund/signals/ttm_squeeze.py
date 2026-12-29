"""TTM Squeeze momentum — OHLC-only (Futu-safe).

Long when Bollinger is outside Keltner (squeeze off) *and* linear-regression
momentum of typical price is *above* a floor. Distinct from nr7,
vol_contraction, bb_pctb, and keltner.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _sma(vals: list[float], n: int) -> float | None:
    if len(vals) < n:
        return None
    return sum(vals[-n:]) / n


def _std(vals: list[float], n: int) -> float | None:
    if len(vals) < n:
        return None
    window = vals[-n:]
    m = sum(window) / n
    var = sum((x - m) ** 2 for x in window) / n
    return sqrt(var)


def _atr(highs: list[float], lows: list[float], closes: list[float], n: int) -> float | None:
    if len(closes) < n + 1:
        return None
    trs = []
    for i in range(1, len(closes)):
        tr = max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1]))
        trs.append(tr)
    if len(trs) < n:
        return None
    return sum(trs[-n:]) / n


def _linreg_slope(vals: list[float], n: int) -> float | None:
    if len(vals) < n or n < 2:
        return None
    window = vals[-n:]
    x_mean = (n - 1) / 2.0
    y_mean = sum(window) / n
    num = sum((i - x_mean) * (y - y_mean) for i, y in enumerate(window))
    den = sum((i - x_mean) ** 2 for i in range(n))
    if den < 1e-12:
        return None
    return num / den


def _ttm(
    highs: list[float],
    lows: list[float],
    closes: list[float],
    bb_period: int,
    bb_mult: float,
    kc_period: int,
    kc_mult: float,
    mom_period: int,
) -> tuple[bool, float] | None:
    need = max(bb_period, kc_period, mom_period) + 2
    if len(closes) < need:
        return None
    typical = [(h + l + c) / 3.0 for h, l, c in zip(highs, lows, closes)]
    mid = _sma(closes, bb_period)
    sd = _std(closes, bb_period)
    atr = _atr(highs, lows, closes, kc_period)
    kc_mid = _sma(closes, kc_period)
    slope = _linreg_slope(typical, mom_period)
    if None in (mid, sd, atr, kc_mid, slope) or mid is None or sd is None or atr is None or kc_mid is None or slope is None:
        return None
    bb_upper = mid + bb_mult * sd
    bb_lower = mid - bb_mult * sd
    kc_upper = kc_mid + kc_mult * atr
    kc_lower = kc_mid - kc_mult * atr
    squeeze_on = bb_lower > kc_lower and bb_upper < kc_upper
    return (not squeeze_on), slope


class TtmSqueezeModel(QuantModel):
    """Long-only TTM Squeeze momentum strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        bb_period: int = 20,
        bb_mult: float = 2.0,
        kc_period: int = 20,
        kc_mult: float = 1.5,
        mom_period: int = 20,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_mom: float = 0.0,
        scale: float = 0.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if bb_period < 2 or kc_period < 2 or mom_period < 2:
            raise ValueError("invalid periods")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._bb_period = bb_period
        self._bb_mult = bb_mult
        self._kc_period = kc_period
        self._kc_mult = kc_mult
        self._mom_period = mom_period
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_mom = min_mom
        self._scale = scale

    @property
    def name(self) -> str:
        return "ttm_squeeze"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._bb_period, self._kc_period, self._mom_period) + 20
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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        closes = [float(b.close) for b in bars]
        out = _ttm(
            highs, lows, closes,
            self._bb_period, self._bb_mult,
            self._kc_period, self._kc_mult,
            self._mom_period,
        )
        if out is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ttm_undefined"},
            )
        squeeze_off, mom = out
        c = closes[-1]
        score = (mom / c * 100.0) if c > 1e-12 else 0.0
        if (not squeeze_off) or score < self._min_mom:
            hard = 0.0
        else:
            hard = min(1.0, (score - self._min_mom) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "squeeze_off": squeeze_off,
                "mom": mom,
                "score": score,
                "hard": hard,
                "tilt": self._tilt,
                "min_mom": self._min_mom,
                "scale": self._scale,
            },
        )
