"""CLV-confirmed residual — OHLC-only (Futu-safe).

Long when close-location-value is bullish AND recent beta residual mean
is positive. Distinct from closing_strength, volume_resid, ols_ir,
clv_volume, and net_pressure.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _beta_resid_mean(stock: list[float], bench: list[float]) -> float | None:
    n = min(len(stock), len(bench))
    if n < 5:
        return None
    s, b = stock[-n:], bench[-n:]
    sr, br = [], []
    for i in range(1, n):
        if s[i - 1] > 0 and b[i - 1] > 0:
            sr.append(s[i] / s[i - 1] - 1.0)
            br.append(b[i] / b[i - 1] - 1.0)
    m = len(sr)
    if m < 5:
        return None
    mean_s = sum(sr) / m
    mean_b = sum(br) / m
    var_b = sum((x - mean_b) ** 2 for x in br)
    if var_b <= 1e-18:
        return mean_s
    cov = sum((sr[i] - mean_s) * (br[i] - mean_b) for i in range(m))
    beta = cov / var_b
    resid = [sr[i] - beta * br[i] for i in range(m)]
    return sum(resid) / len(resid)


class ClvResidModel(QuantModel):
    """Long when CLV and idio residual both confirm."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 20,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_clv: float = 0.15,
        min_resid: float = 0.0005,
        scale: float = 0.008,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 5:
            raise ValueError("lookback_days must be >= 5")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_clv = min_clv
        self._min_resid = min_resid
        self._scale = scale

    @property
    def name(self) -> str:
        return "clv_resid"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 15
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
        last = bars[-1]
        hi, lo, cl = float(last.high), float(last.low), float(last.close)
        rng = hi - lo
        clv = 0.0 if rng <= 1e-12 else (2.0 * (cl - lo) / rng) - 1.0
        s = [float(b.close) for b in bars]
        b = [float(x.close) for x in bench]
        mean_r = _beta_resid_mean(s[-(self._lookback_days + 1) :], b[-(self._lookback_days + 1) :])
        if mean_r is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "short_resid"},
            )
        if clv < self._min_clv or mean_r <= self._min_resid:
            hard = 0.0
        else:
            clv_part = min(1.0, (clv - self._min_clv) / (1.0 - self._min_clv + 1e-9))
            r_part = min(1.0, (mean_r - self._min_resid) / self._scale)
            hard = min(1.0, 0.45 * clv_part + 0.55 * r_part)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "clv": clv,
                "mean_r": mean_r,
                "hard": hard,
                "tilt": self._tilt,
                "min_clv": self._min_clv,
                "min_resid": self._min_resid,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "benchmark": self._benchmark,
            },
        )
