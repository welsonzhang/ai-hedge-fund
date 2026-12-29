"""ADX trend strength — OHLC only (Futu-safe).

Long when ADX(N) is *above* a floor (strong trend regime). Uses +DI/−DI
Wilder smoothing on true range. Distinct from atr_ratio (single-bar TR/ATR),
donchian (breakout level), and efficiency_ratio (path net/length).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.atr_breakout import AtrBreakoutModel
from hedge_fund.signals.base import QuantModel


class AdxModel(QuantModel):
    """Long-only ADX trend-strength gate."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 14,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_adx: float = 25.0,
        scale: float = 25.0,
        require_plus_di: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        if min_adx <= 0 or scale <= 0:
            raise ValueError("min_adx and scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_adx = min_adx
        self._scale = scale
        self._require_plus_di = require_plus_di

    @property
    def name(self) -> str:
        return "adx"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days * 3
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, self._lookback_days + 2):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        period = self._lookback_days
        window = bars[-(period * 2 + 2) :]
        trs = AtrBreakoutModel._true_ranges(window)
        plus_dm: list[float] = []
        minus_dm: list[float] = []
        for i in range(1, len(window)):
            h = float(getattr(window[i], "high", window[i].close) or window[i].close)
            l = float(getattr(window[i], "low", window[i].close) or window[i].close)
            ph = float(getattr(window[i - 1], "high", window[i - 1].close) or window[i - 1].close)
            pl = float(getattr(window[i - 1], "low", window[i - 1].close) or window[i - 1].close)
            up = h - ph
            down = pl - l
            plus_dm.append(up if up > down and up > 0 else 0.0)
            minus_dm.append(down if down > up and down > 0 else 0.0)
        if len(trs) < period or len(plus_dm) < period:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_dm"},
            )
        # Align TR with DM (both length len(window)-1)
        tr_series = trs[-len(plus_dm) :]
        atr = sum(tr_series[:period]) / period
        pdm = sum(plus_dm[:period]) / period
        mdm = sum(minus_dm[:period]) / period
        dx_vals: list[float] = []
        for i in range(period, len(plus_dm)):
            atr = (atr * (period - 1) + tr_series[i]) / period
            pdm = (pdm * (period - 1) + plus_dm[i]) / period
            mdm = (mdm * (period - 1) + minus_dm[i]) / period
            if atr <= 1e-18:
                continue
            pdi = 100.0 * pdm / atr
            mdi = 100.0 * mdm / atr
            denom = pdi + mdi
            dx = 0.0 if denom <= 1e-18 else 100.0 * abs(pdi - mdi) / denom
            dx_vals.append(dx)
        if len(dx_vals) < period:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_dx"},
            )
        adx = sum(dx_vals[:period]) / period
        for dx in dx_vals[period:]:
            adx = (adx * (period - 1) + dx) / period
        # Final +DI/−DI from last smoothed state
        pdi = 100.0 * pdm / atr if atr > 1e-18 else 0.0
        mdi = 100.0 * mdm / atr if atr > 1e-18 else 0.0
        di_ok = (not self._require_plus_di) or (pdi >= mdi)
        if adx < self._min_adx or not di_ok:
            hard = 0.0
        else:
            hard = min(1.0, (adx - self._min_adx) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "adx": adx,
                "plus_di": pdi,
                "minus_di": mdi,
                "hard": hard,
                "tilt": self._tilt,
                "min_adx": self._min_adx,
                "scale": self._scale,
                "require_plus_di": self._require_plus_di,
            },
        )
