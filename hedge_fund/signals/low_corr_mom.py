"""Low-correlation momentum — OHLC-only (Futu-safe).

Long when lookback return is positive AND rolling correlation to SPY
is below a ceiling (idio momentum). Distinct from residual_corr,
residual_momentum, spy_excess_mom, correlation_break, and idio_slope.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _rets(closes: list[float]) -> list[float]:
    out = []
    for i in range(1, len(closes)):
        if closes[i - 1] > 0:
            out.append(closes[i] / closes[i - 1] - 1.0)
    return out


def _corr(a: list[float], b: list[float]) -> float:
    n = min(len(a), len(b))
    if n < 5:
        return 1.0
    a, b = a[-n:], b[-n:]
    ma = sum(a) / n
    mb = sum(b) / n
    num = sum((a[i] - ma) * (b[i] - mb) for i in range(n))
    da = sqrt(sum((x - ma) ** 2 for x in a))
    db = sqrt(sum((x - mb) ** 2 for x in b))
    if da <= 1e-18 or db <= 1e-18:
        return 0.0
    return num / (da * db)


class LowCorrMomModel(QuantModel):
    """Long idio momentum: positive return with low SPY correlation."""

    investment_approach = "long_only"
    horizon_days = 60

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        corr_window: int = 42,
        min_bars: int = 80,
        tilt: float = 0.5,
        max_corr: float = 0.55,
        min_ret: float = 0.03,
        scale: float = 0.15,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 15:
            raise ValueError("lookback_days must be >= 15")
        if corr_window < 10:
            raise ValueError("corr_window must be >= 10")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._corr_window = corr_window
        self._min_bars = min_bars
        self._tilt = tilt
        self._max_corr = max_corr
        self._min_ret = min_ret
        self._scale = scale

    @property
    def name(self) -> str:
        return "low_corr_mom"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._lookback_days, self._corr_window) + 20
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
        if s[-(self._lookback_days + 1)] <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        ret = s[-1] / s[-(self._lookback_days + 1)] - 1.0
        sr = _rets(s[-(self._corr_window + 1) :])
        br = _rets(b[-(self._corr_window + 1) :])
        corr = _corr(sr, br)
        if ret <= self._min_ret or corr >= self._max_corr:
            hard = 0.0
        else:
            ret_part = min(1.0, (ret - self._min_ret) / self._scale)
            corr_part = min(1.0, (self._max_corr - corr) / max(self._max_corr, 1e-9))
            hard = min(1.0, 0.6 * ret_part + 0.4 * corr_part)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ret": ret,
                "corr": corr,
                "hard": hard,
                "tilt": self._tilt,
                "max_corr": self._max_corr,
                "min_ret": self._min_ret,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
                "corr_window": self._corr_window,
                "benchmark": self._benchmark,
            },
        )
