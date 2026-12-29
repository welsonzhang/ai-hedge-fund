"""ADV trend + momentum — OHLC+volume (Futu-safe).

Long when short ADV > long ADV (rising liquidity) *and* lookback return > 0.
Distinct from relative_volume (vs own history ratio), volume_trend (price×vol),
and volume_flow.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class AdvTrendModel(QuantModel):
    """Long-only rising ADV + positive return strength."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        short_days: int = 10,
        long_days: int = 40,
        mom_days: int = 20,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_ratio: float = 1.0,
        scale: float = 0.3,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if short_days < 2 or long_days <= short_days or mom_days < 2:
            raise ValueError("invalid day bounds")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._short_days = short_days
        self._long_days = long_days
        self._mom_days = mom_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_ratio = min_ratio
        self._scale = scale

    @property
    def name(self) -> str:
        return "adv_trend"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = max(self._long_days, self._mom_days) + 20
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
        vols = [max(0.0, float(b.volume)) for b in bars]
        closes = [float(b.close) for b in bars]
        short_adv = sum(vols[-self._short_days :]) / self._short_days
        long_adv = sum(vols[-self._long_days :]) / self._long_days
        if long_adv <= 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "adv_undefined"},
            )
        ratio = short_adv / long_adv
        base = closes[-(self._mom_days + 1)]
        if base <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "ret_undefined"},
            )
        ret = closes[-1] / base - 1.0
        if ret <= 0 or ratio <= self._min_ratio:
            hard = 0.0
        else:
            hard = min(1.0, (ratio - self._min_ratio) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "adv_ratio": ratio,
                "ret": ret,
                "hard": hard,
                "tilt": self._tilt,
                "min_ratio": self._min_ratio,
                "scale": self._scale,
                "short_days": self._short_days,
                "long_days": self._long_days,
                "mom_days": self._mom_days,
            },
        )
