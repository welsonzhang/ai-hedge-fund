"""Volume-gated residual sum — OHLC-only (Futu-safe).

21d beta residual sum gated on elevated relative volume. Distinct from
resid_sum (no volume), volume_resid (mean residual), and volume_thrust.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _beta_resid(stock: list[float], bench: list[float]) -> list[float]:
    n = min(len(stock), len(bench))
    if n < 3:
        return []
    s, b = stock[-n:], bench[-n:]
    sr, br = [], []
    for i in range(1, n):
        if s[i - 1] > 0 and b[i - 1] > 0:
            sr.append(s[i] / s[i - 1] - 1.0)
            br.append(b[i] / b[i - 1] - 1.0)
    m = len(sr)
    if m < 2:
        return []
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return list(sr)
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    beta = cov / var_b
    return [sr[i] - beta * br[i] for i in range(m)]


class VolResidSumModel(QuantModel):
    """Long when residual sum is elevated with above-average volume."""

    investment_approach = "long_only"
    horizon_days = 21

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 21,
        vol_lookback: int = 20,
        min_bars: int = 50,
        tilt: float = 0.5,
        min_sum: float = 0.02,
        min_rel_vol: float = 1.05,
        scale: float = 0.08,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 10:
            raise ValueError("lookback_days must be >= 10")
        if vol_lookback < 5:
            raise ValueError("vol_lookback must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._vol_lookback = vol_lookback
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_sum = min_sum
        self._min_rel_vol = min_rel_vol
        self._scale = scale

    @property
    def name(self) -> str:
        return "vol_resid_sum"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._lookback_days, self._vol_lookback) + 25
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        bench = [b for b in data_client.get_prices(self._benchmark, start, date) if b.time[:10] <= date]
        if len(bars) < max(self._min_bars, need) or len(bench) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        s = [float(b.close) for b in bars]
        b = [float(x.close) for x in bench]
        resid = _beta_resid(s[-(self._lookback_days + 1) :], b[-(self._lookback_days + 1) :])
        if len(resid) < 8:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_resid"},
            )
        vols = [float(x.volume) for x in bars[-(self._vol_lookback + 1) :]]
        if len(vols) < self._vol_lookback or sum(vols[:-1]) <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_volume"},
            )
        avg_vol = sum(vols[:-1]) / (len(vols) - 1)
        rel_vol = vols[-1] / avg_vol if avg_vol > 0 else 0.0
        rsum = sum(resid)
        if rsum <= self._min_sum or rel_vol < self._min_rel_vol:
            hard = 0.0
        else:
            hard = min(1.0, (rsum - self._min_sum) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "resid_sum": rsum,
                "rel_vol": rel_vol,
                "hard": hard,
                "tilt": self._tilt,
                "min_sum": self._min_sum,
                "min_rel_vol": self._min_rel_vol,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
