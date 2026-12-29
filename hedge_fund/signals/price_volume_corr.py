"""Price–volume correlation — OHLC-only (Futu-safe).

corr(returns, Δlog volume) over lookback. Long when corr is high (demand-driven
rallies) and lookback return > 0. Distinct from volume_flow, volume_trend,
obv, and relative_volume.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import log, sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _corr(xs: list[float], ys: list[float]) -> float | None:
    n = min(len(xs), len(ys))
    if n < 10:
        return None
    x = xs[-n:]
    y = ys[-n:]
    mx = sum(x) / n
    my = sum(y) / n
    vx = sum((a - mx) ** 2 for a in x) / n
    vy = sum((b - my) ** 2 for b in y) / n
    if vx <= 1e-18 or vy <= 1e-18:
        return None
    cov = sum((x[i] - mx) * (y[i] - my) for i in range(n)) / n
    return cov / (sqrt(vx) * sqrt(vy))


class PriceVolumeCorrModel(QuantModel):
    """Long-only high price–volume correlation + positive return strength."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        lookback_days: int = 40,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_corr: float = 0.15,
        scale: float = 0.4,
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
        self._min_corr = min_corr
        self._scale = scale

    @property
    def name(self) -> str:
        return "price_volume_corr"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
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
        vols = [max(float(b.volume), 1.0) for b in bars]
        rets = []
        dvols = []
        for i in range(1, len(closes)):
            if closes[i - 1] > 0:
                rets.append(closes[i] / closes[i - 1] - 1.0)
            else:
                rets.append(0.0)
            dvols.append(log(vols[i]) - log(vols[i - 1]))
        if len(rets) < self._lookback_days:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_rets"},
            )
        r_w = rets[-self._lookback_days :]
        v_w = dvols[-self._lookback_days :]
        c = _corr(r_w, v_w)
        if c is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "corr_undefined"},
            )
        total_ret = closes[-1] / closes[-(self._lookback_days + 1)] - 1.0 if closes[-(self._lookback_days + 1)] > 0 else 0.0
        if total_ret <= 0 or c <= self._min_corr:
            hard = 0.0
        else:
            hard = min(1.0, (c - self._min_corr) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "pv_corr": c,
                "lookback_ret": total_ret,
                "hard": hard,
                "tilt": self._tilt,
                "min_corr": self._min_corr,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
