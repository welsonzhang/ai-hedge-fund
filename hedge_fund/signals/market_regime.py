"""Market-regime filter — prices only (Futu-safe).

Uses the benchmark's trailing return to mark risk-on vs risk-off. Every
ticker receives the same conviction so the sleeve behaves like a regime
gate over an equal-weight book when blended long-only.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class MarketRegimeModel(QuantModel):
    """Long-only risk-on/risk-off from benchmark lookback return."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 40,
        risk_off_conviction: float = 0.0,
    ) -> None:
        # Default 0.0 → no positive views in risk-off → sleeve goes to cash
        # after long_only blend (equal positive convictions would still normalize
        # to a full EW book). Set >0 only if you want a partial EW floor.
        if not 0.0 <= risk_off_conviction <= 1.0:
            raise ValueError("risk_off_conviction must be in [0, 1]")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._risk_off = risk_off_conviction
        self._cache: dict[str, tuple[float, dict]] = {}

    @property
    def name(self) -> str:
        return "market_regime"

    def _regime(self, date: str, data_client: DataClient) -> tuple[float, dict]:
        hit = self._cache.get(date)
        if hit is not None:
            return hit
        start = (date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 3)).isoformat()
        bars = [b for b in data_client.get_prices(self._benchmark, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            value, meta = 0.0, {"abstained": True, "reason": "insufficient_bars"}
        else:
            window = bars[-self._lookback_days :]
            first, last = window[0].close, window[-1].close
            if first <= 0 or last <= 0:
                value, meta = 0.0, {"abstained": True, "reason": "bad_price"}
            else:
                ret = last / first - 1.0
                risk_on = ret > 0.0
                value = 1.0 if risk_on else self._risk_off
                meta = {
                    "benchmark": self._benchmark,
                    "lookback_return": ret,
                    "risk_on": risk_on,
                    "bars": len(window),
                }
        self._cache[date] = (value, meta)
        return value, meta

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        value, meta = self._regime(date, data_client)
        if meta.get("abstained"):
            return Signal(model_name=self.name, ticker=ticker, date=date, value=0.0, metadata=meta)
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(value),
            metadata=meta,
        )
