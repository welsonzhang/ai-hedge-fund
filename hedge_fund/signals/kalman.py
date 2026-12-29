"""1D Kalman filter distance — OHLC-only (Futu-safe).

Constant-velocity Kalman on close. Long when (close − level) / close is
*above* a floor, distinct from linreg, sma_distance, tema, and mcginley.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _kalman_level(closes: list[float], process_var: float, measure_var: float) -> float | None:
    if len(closes) < 5 or process_var <= 0 or measure_var <= 0:
        return None
    # state: [level, velocity]
    x = closes[0]
    v = 0.0
    p00, p01, p10, p11 = 1.0, 0.0, 0.0, 1.0
    q = process_var
    r = measure_var
    for z in closes[1:]:
        # predict
        x_pred = x + v
        v_pred = v
        p00n = p00 + p01 + p10 + p11 + q
        p01n = p01 + p11
        p10n = p10 + p11
        p11n = p11 + q
        # update
        y = z - x_pred
        s = p00n + r
        k0 = p00n / s
        k1 = p10n / s
        x = x_pred + k0 * y
        v = v_pred + k1 * y
        p00 = (1.0 - k0) * p00n
        p01 = (1.0 - k0) * p01n
        p10 = p10n - k1 * p00n
        p11 = p11n - k1 * p01n
    return x


class KalmanModel(QuantModel):
    """Long-only Kalman level distance strength."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        process_var: float = 1e-4,
        measure_var: float = 1e-2,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_dist: float = 0.0,
        scale: float = 0.04,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if process_var <= 0 or measure_var <= 0:
            raise ValueError("variances must be positive")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._process_var = process_var
        self._measure_var = measure_var
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_dist = min_dist
        self._scale = scale

    @property
    def name(self) -> str:
        return "kalman"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = 60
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
        level = _kalman_level(closes, self._process_var, self._measure_var)
        c = closes[-1]
        if level is None or c < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "kalman_undefined"},
            )
        dist = (c - level) / c
        if dist < self._min_dist:
            hard = 0.0
        else:
            hard = min(1.0, (dist - self._min_dist) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "dist": dist,
                "level": level,
                "hard": hard,
                "tilt": self._tilt,
                "min_dist": self._min_dist,
                "scale": self._scale,
                "process_var": self._process_var,
                "measure_var": self._measure_var,
            },
        )
