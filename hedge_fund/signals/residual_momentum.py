"""Cross-sectional residual momentum vs a benchmark — prices only.

Overweight names whose lookback return exceeded the benchmark (positive
residual). Distinct from absolute ``momentum`` and from residual
mean-reversion (``stat_arb``).

Optional ``halflife_days`` switches the lookback return to an exponentially
weighted sum of daily returns (recent days weigh more) while keeping the
same residual → hard → tilt path.

Optional ``skip_days`` drops the most recent N sessions from the formation
window (Jegadeesh–Titman 12–1 style), so the residual ends ``skip_days``
before ``date``. Default 0 preserves prior behavior.

Optional ``require_abs_positive`` (Asness-style dual momentum) zeros hard
conviction unless the ticker's absolute lookback return is also positive,
even when the residual vs the benchmark is positive. Default False.

Optional ``min_efficiency_ratio`` applies a Kaufman ER floor on the same
formation window (net move / path length). Residuals in choppy paths below
the floor get zero hard conviction. Default None disables the gate.

Optional ``min_avg_clv`` requires the average close-location value over the
last ``clv_lookback`` formation bars to be at least the floor (buying-pressure
confirm). Soft floors near 0.0 may clear the gate after volume freeze.

Optional ``max_avg_upper_wick`` requires the average upper-wick share of the
bar range over ``clv_lookback`` bars to be at most the ceiling (acceptance at
highs). Soft ceilings near 0.5 may clear after volume freeze.

Optional ``min_rel_volume`` requires the latest bar's volume to be at least
this multiple of the formation-window average volume before hard conviction
fires (volume confirmation). Default None disables the gate.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta
from math import sqrt

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel

_RESIDUAL_MOM_TILT = 0.5


class ResidualMomentumModel(QuantModel):
    """Long-only residual momentum vs a benchmark (default SPY)."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        benchmark: str = "SPY",
        lookback_days: int = 120,
        min_bars: int = 40,
        tilt: float = _RESIDUAL_MOM_TILT,
        scale: float = 0.20,
        inv_vol_ref: float | None = None,
        halflife_days: float | None = None,
        confirm_days: int = 1,
        skip_days: int = 0,
        require_abs_positive: bool = False,
        min_efficiency_ratio: float | None = None,
        min_rel_volume: float | None = None,
        min_avg_clv: float | None = None,
        clv_lookback: int = 10,
        max_avg_upper_wick: float | None = None,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        if inv_vol_ref is not None and inv_vol_ref <= 0:
            raise ValueError("inv_vol_ref must be positive")
        if halflife_days is not None and halflife_days <= 0:
            raise ValueError("halflife_days must be positive")
        if confirm_days < 1:
            raise ValueError("confirm_days must be >= 1")
        if skip_days < 0:
            raise ValueError("skip_days must be >= 0")
        if min_efficiency_ratio is not None and not 0.0 <= min_efficiency_ratio <= 1.0:
            raise ValueError("min_efficiency_ratio must be in [0, 1]")
        if min_rel_volume is not None and min_rel_volume <= 0:
            raise ValueError("min_rel_volume must be positive")
        if min_avg_clv is not None and not -1.0 <= min_avg_clv <= 1.0:
            raise ValueError("min_avg_clv must be in [-1, 1]")
        if clv_lookback < 1:
            raise ValueError("clv_lookback must be >= 1")
        if max_avg_upper_wick is not None and not 0.0 < max_avg_upper_wick <= 1.0:
            raise ValueError("max_avg_upper_wick must be in (0, 1]")
        self._benchmark = benchmark
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._inv_vol_ref = inv_vol_ref
        self._halflife_days = halflife_days
        self._confirm_days = confirm_days
        self._skip_days = skip_days
        self._require_abs_positive = require_abs_positive
        self._min_efficiency_ratio = min_efficiency_ratio
        self._min_rel_volume = min_rel_volume
        self._min_avg_clv = min_avg_clv
        self._clv_lookback = clv_lookback
        self._max_avg_upper_wick = max_avg_upper_wick
        self._bench_cache: dict[str, float | None] = {}

    @staticmethod
    def _realized_vol(closes: list[float]) -> float:
        rets = [closes[i] / closes[i - 1] - 1.0 for i in range(1, len(closes)) if closes[i - 1] > 0]
        if len(rets) < 2:
            return 0.0
        mean = sum(rets) / len(rets)
        var = sum((r - mean) ** 2 for r in rets) / (len(rets) - 1)
        return sqrt(var) * sqrt(252.0)

    @staticmethod
    def _window_return(closes: list[float], *, halflife_days: float | None) -> float | None:
        """Simple total return, or EWM-weighted daily-return × n when half-life set."""
        if len(closes) < 2:
            return None
        first, last = closes[0], closes[-1]
        if first <= 0 or last <= 0:
            return None
        if halflife_days is None:
            return last / first - 1.0
        rets = [
            closes[i] / closes[i - 1] - 1.0
            for i in range(1, len(closes))
            if closes[i - 1] > 0 and closes[i] > 0
        ]
        if not rets:
            return None
        n = len(rets)
        weights = [0.5 ** ((n - 1 - i) / halflife_days) for i in range(n)]
        wsum = sum(weights)
        if wsum <= 0:
            return None
        avg = sum(w * r for w, r in zip(weights, rets)) / wsum
        return avg * n

    @property
    def name(self) -> str:
        return "residual_momentum"

    def _benchmark_return(self, date: str, data_client: DataClient) -> float | None:
        if date in self._bench_cache:
            return self._bench_cache[date]
        start = (date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 2)).isoformat()
        bars = [b for b in data_client.get_prices(self._benchmark, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            self._bench_cache[date] = None
            return None
        window = bars[-self._lookback_days :]
        ret = self._window_return([b.close for b in window], halflife_days=self._halflife_days)
        self._bench_cache[date] = ret
        return ret

    def _residual_ending_at(
        self,
        ticker_closes: list[float],
        bench_closes: list[float],
        end_idx: int,
    ) -> float | None:
        """Residual using lookback windows ending at ``end_idx`` (inclusive)."""
        start = end_idx - self._lookback_days + 1
        if start < 0 or end_idx >= len(ticker_closes) or end_idx >= len(bench_closes):
            return None
        t_ret = self._window_return(
            ticker_closes[start : end_idx + 1], halflife_days=self._halflife_days
        )
        b_ret = self._window_return(
            bench_closes[start : end_idx + 1], halflife_days=self._halflife_days
        )
        if t_ret is None or b_ret is None:
            return None
        return t_ret - b_ret

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + self._confirm_days + self._skip_days + 5
        start = (date_cls.fromisoformat(date) - timedelta(days=need * 3)).isoformat()
        bench_bars = [
            b for b in data_client.get_prices(self._benchmark, start, date) if b.time[:10] <= date
        ]
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        min_needed = self._lookback_days + self._confirm_days + self._skip_days - 1
        if len(bars) < max(self._min_bars, min_needed) or len(bench_bars) < max(
            self._min_bars, min_needed
        ):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        # Align on common dates (Futu bars are session-dated).
        by_date_t = {b.time[:10]: b.close for b in bars}
        by_vol_t = {b.time[:10]: getattr(b, "volume", 0) or 0 for b in bars}
        by_hlc_t = {
            b.time[:10]: (
                float(getattr(b, "open", b.close) or b.close),
                float(getattr(b, "high", b.close) or b.close),
                float(getattr(b, "low", b.close) or b.close),
                float(b.close),
            )
            for b in bars
        }
        by_date_b = {b.time[:10]: b.close for b in bench_bars}
        dates = sorted(set(by_date_t) & set(by_date_b))
        if len(dates) < max(self._min_bars, min_needed):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_aligned_bars"},
            )
        ticker_closes = [by_date_t[d] for d in dates]
        ticker_vols = [int(by_vol_t.get(d, 0) or 0) for d in dates]
        ticker_hlc = [by_hlc_t[d] for d in dates]
        bench_closes = [by_date_b[d] for d in dates]
        # Formation window ends skip_days before as-of (12–1 style when skip≈21).
        end_idx = len(dates) - 1 - self._skip_days
        residual = self._residual_ending_at(ticker_closes, bench_closes, end_idx)
        if residual is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        form_start = end_idx - self._lookback_days + 1
        abs_ret = self._window_return(
            ticker_closes[form_start : end_idx + 1], halflife_days=self._halflife_days
        )
        confirmed = True
        if self._confirm_days > 1:
            for back in range(self._confirm_days):
                r = self._residual_ending_at(
                    ticker_closes, bench_closes, end_idx - back
                )
                if r is None or r <= 0.0:
                    confirmed = False
                    break
        abs_ok = (not self._require_abs_positive) or (abs_ret is not None and abs_ret > 0.0)
        # Kaufman ER on the same formation closes (path efficiency of the trend).
        er = None
        if len(window := ticker_closes[form_start : end_idx + 1]) >= 2:
            net = window[-1] - window[0]
            path = sum(abs(window[i] - window[i - 1]) for i in range(1, len(window)))
            er = 0.0 if path <= 1e-12 else abs(net) / path
        er_ok = self._min_efficiency_ratio is None or (
            er is not None and er >= self._min_efficiency_ratio
        )
        rel_vol = None
        vol_ok = True
        if self._min_rel_volume is not None:
            form_vols = ticker_vols[form_start : end_idx + 1]
            avg_vol = sum(form_vols) / len(form_vols) if form_vols else 0.0
            last_vol = float(ticker_vols[end_idx]) if 0 <= end_idx < len(ticker_vols) else 0.0
            rel_vol = (last_vol / avg_vol) if avg_vol > 0 else 0.0
            vol_ok = rel_vol >= self._min_rel_volume
        avg_clv = None
        clv_ok = True
        if self._min_avg_clv is not None:
            clv_start = max(0, end_idx - self._clv_lookback + 1)
            clvs: list[float] = []
            for _o, high, low, close in ticker_hlc[clv_start : end_idx + 1]:
                span = high - low
                if high <= 0 or low <= 0 or close <= 0:
                    continue
                clvs.append(0.0 if span <= 1e-12 else ((close - low) - (high - close)) / span)
            avg_clv = (sum(clvs) / len(clvs)) if clvs else None
            clv_ok = avg_clv is not None and avg_clv >= self._min_avg_clv
        avg_upper = None
        upper_ok = True
        if self._max_avg_upper_wick is not None:
            uw_start = max(0, end_idx - self._clv_lookback + 1)
            uppers: list[float] = []
            for open_px, high, low, close in ticker_hlc[uw_start : end_idx + 1]:
                span = high - low
                if high <= 0 or low <= 0 or close <= 0 or open_px <= 0 or high < low:
                    continue
                body_hi = max(open_px, close)
                uppers.append(0.0 if span <= 1e-12 else max(0.0, (high - body_hi) / span))
            avg_upper = (sum(uppers) / len(uppers)) if uppers else None
            upper_ok = avg_upper is not None and avg_upper <= self._max_avg_upper_wick
        hard = (
            0.0
            if residual <= 0.0
            or not confirmed
            or not abs_ok
            or not er_ok
            or not vol_ok
            or not clv_ok
            or not upper_ok
            else min(1.0, residual / self._scale)
        )
        vol = None
        vol_factor = 1.0
        window = ticker_closes[form_start : end_idx + 1]
        if self._inv_vol_ref is not None and hard > 0.0:
            vol = self._realized_vol(window)
            if vol > 1e-9:
                # Clip so a single calm name cannot dominate the sleeve.
                vol_factor = min(2.0, max(0.5, self._inv_vol_ref / vol))
                hard = min(1.0, hard * vol_factor)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        # Keep bench cache warm for callers / tests that inspect it.
        self._bench_cache[date] = self._window_return(
            bench_closes[form_start : end_idx + 1], halflife_days=self._halflife_days
        )
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "ticker_return": residual + (self._bench_cache[date] or 0.0),
                "benchmark_return": self._bench_cache[date],
                "absolute_return": abs_ret,
                "residual": residual,
                "hard": hard,
                "tilt": self._tilt,
                "halflife_days": self._halflife_days,
                "confirm_days": self._confirm_days,
                "skip_days": self._skip_days,
                "require_abs_positive": self._require_abs_positive,
                "abs_ok": abs_ok,
                "efficiency_ratio": er,
                "min_efficiency_ratio": self._min_efficiency_ratio,
                "er_ok": er_ok,
                "rel_volume": rel_vol,
                "min_rel_volume": self._min_rel_volume,
                "vol_ok": vol_ok,
                "avg_clv": avg_clv,
                "min_avg_clv": self._min_avg_clv,
                "clv_lookback": self._clv_lookback,
                "clv_ok": clv_ok,
                "avg_upper_wick": avg_upper,
                "max_avg_upper_wick": self._max_avg_upper_wick,
                "upper_ok": upper_ok,
                "confirmed": confirmed,
                "realized_vol": vol,
                "vol_factor": vol_factor,
                "bars": len(window),
            },
        )
