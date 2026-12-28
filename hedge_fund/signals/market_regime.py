"""Market-regime filter — prices only (Futu-safe).

Uses the benchmark's trailing return (and optional realized-vol cap) to mark
risk-on vs risk-off. Every ticker receives the same conviction so the sleeve
behaves like a regime gate over an equal-weight book when blended long-only.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class MarketRegimeModel(QuantModel):
    """Long-only risk-on/risk-off from benchmark lookback return (+ optional vol)."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 60,
        min_bars: int = 40,
        risk_off_conviction: float = 0.0,
        vol_lookback_days: int | None = None,
        max_realized_vol: float | None = None,
        confirm_days: int = 1,
    ) -> None:
        # Default 0.0 → no positive views in risk-off → sleeve goes to cash
        # after long_only blend (equal positive convictions would still normalize
        # to a full EW book). Set >0 only if you want a partial EW floor.
        if not 0.0 <= risk_off_conviction <= 1.0:
            raise ValueError("risk_off_conviction must be in [0, 1]")
        if (vol_lookback_days is None) ^ (max_realized_vol is None):
            raise ValueError("vol_lookback_days and max_realized_vol must be set together")
        if vol_lookback_days is not None and vol_lookback_days < 2:
            raise ValueError("vol_lookback_days must be >= 2")
        if max_realized_vol is not None and max_realized_vol <= 0:
            raise ValueError("max_realized_vol must be positive")
        if confirm_days < 1:
            raise ValueError("confirm_days must be >= 1")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._risk_off = risk_off_conviction
        self._vol_lookback = vol_lookback_days
        self._max_vol = max_realized_vol
        self._confirm_days = confirm_days
        self._cache: dict[str, tuple[float, dict]] = {}

    @property
    def name(self) -> str:
        return "market_regime"

    @staticmethod
    def _realized_vol(closes: list[float]) -> float:
        """Annualized stdev of simple daily returns (252 * daily)."""
        rets = [closes[i] / closes[i - 1] - 1.0 for i in range(1, len(closes)) if closes[i - 1] > 0]
        if len(rets) < 2:
            return 0.0
        mean = sum(rets) / len(rets)
        var = sum((r - mean) ** 2 for r in rets) / (len(rets) - 1)
        return sqrt(var) * sqrt(252.0)

    def _raw_risk_on(
        self, bars: list, end_idx: int
    ) -> tuple[bool, bool, bool, float | None, float | None]:
        """Return (risk_on, trend_on, vol_ok, ret, vol) for bars[: end_idx + 1]."""
        if end_idx + 1 < self._min_bars:
            return False, False, True, None, None
        hist = bars[: end_idx + 1]
        if len(hist) < self._lookback_days:
            return False, False, True, None, None
        window = hist[-self._lookback_days :]
        first, last = window[0].close, window[-1].close
        if first <= 0 or last <= 0:
            return False, False, True, None, None
        ret = last / first - 1.0
        trend_on = ret > 0.0
        vol = None
        vol_ok = True
        if self._vol_lookback is not None and self._max_vol is not None:
            if len(hist) < self._vol_lookback:
                return False, trend_on, False, ret, None
            vol = self._realized_vol([b.close for b in hist[-self._vol_lookback :]])
            vol_ok = vol <= self._max_vol
        return trend_on and vol_ok, trend_on, vol_ok, ret, vol

    def _regime(self, date: str, data_client: DataClient) -> tuple[float, dict]:
        hit = self._cache.get(date)
        if hit is not None:
            return hit
        need = max(self._lookback_days, self._vol_lookback or 0) + self._confirm_days
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bars = [b for b in data_client.get_prices(self._benchmark, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            value, meta = 0.0, {"abstained": True, "reason": "insufficient_bars"}
        else:
            end_idx = len(bars) - 1
            raw_flags: list[bool] = []
            ret = None
            vol = None
            trend_on = False
            vol_ok = True
            for offset in range(self._confirm_days):
                idx = end_idx - offset
                if idx < 0:
                    raw_flags.append(False)
                    continue
                flag, t_on, v_ok, r, v = self._raw_risk_on(bars, idx)
                raw_flags.append(flag)
                if offset == 0:
                    ret, vol, trend_on, vol_ok = r, v, t_on, v_ok
            # Confirm: every of the last confirm_days must be risk-on.
            risk_on = all(raw_flags) if raw_flags else False
            value = 1.0 if risk_on else self._risk_off
            meta = {
                "benchmark": self._benchmark,
                "lookback_return": ret,
                "risk_on": risk_on,
                "trend_on": trend_on,
                "vol_ok": vol_ok,
                "realized_vol": vol,
                "confirm_days": self._confirm_days,
                "confirm_flags": raw_flags,
                "bars": min(self._lookback_days, len(bars)),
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
