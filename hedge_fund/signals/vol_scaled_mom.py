"""Vol-scaled momentum — OHLC-only (Futu-safe).

sum(ret) / std(ret) over lookback (simple IR of raw returns). Long when
risk-adjusted momentum exceeds a floor. Distinct from mom_atr, sortino,
residual_sharpe, ols_ir, and raw momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt
from statistics import pstdev

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class VolScaledMomModel(QuantModel):
    """Long when raw return IR exceeds a floor."""

    investment_approach = "long_only"
    horizon_days = 42

    def __init__(
        self,
        *,
        lookback_days: int = 63,
        min_bars: int = 70,
        tilt: float = 0.5,
        min_ir: float = 0.4,
        scale: float = 1.5,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 10:
            raise ValueError("lookback_days must be >= 10")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_ir = min_ir
        self._scale = scale

    @property
    def name(self) -> str:
        return "vol_scaled_mom"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 10
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need + 1):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        window = bars[-(self._lookback_days + 1) :]
        rets: list[float] = []
        for i in range(1, len(window)):
            prev = float(window[i - 1].close)
            cur = float(window[i].close)
            if prev <= 0 or cur <= 0:
                continue
            rets.append(cur / prev - 1.0)
        if len(rets) < 10:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_rets"},
            )
        vol = pstdev(rets)
        if vol <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "zero_vol"},
            )
        # annualize-ish: mean/std * sqrt(n) ≈ sum/std / sqrt(n) * n/n ... use sum/std
        ir = sum(rets) / (vol * sqrt(len(rets)))
        if ir <= self._min_ir:
            hard = 0.0
        else:
            hard = min(1.0, (ir - self._min_ir) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ir": ir,
                "sum_ret": sum(rets),
                "vol": vol,
                "hard": hard,
                "tilt": self._tilt,
                "min_ir": self._min_ir,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
