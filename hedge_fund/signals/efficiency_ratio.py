"""Kaufman efficiency ratio — prices only (Futu-safe).

ER = |net lookback move| / sum(|daily moves|). High ER means a smooth trend;
low ER means chop. Long-only conviction rises with ER so the sleeve prefers
efficient trends over noisy drifts — complementary to raw residual momentum.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel

_ER_TILT = 0.5


class EfficiencyRatioModel(QuantModel):
    """Long-only Kaufman efficiency ratio of the close path."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 15,
        tilt: float = _ER_TILT,
        require_up: bool = True,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 2:
            raise ValueError("lookback_days must be >= 2")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._require_up = require_up

    @property
    def name(self) -> str:
        return "efficiency_ratio"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        start = (
            date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 3)
        ).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        need = self._lookback_days + 1
        if len(bars) < max(self._min_bars, need):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars"},
            )
        closes = [b.close for b in bars[-(self._lookback_days + 1) :] if b.close > 0]
        if len(closes) < need:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        net = closes[-1] - closes[0]
        path = sum(abs(closes[i] - closes[i - 1]) for i in range(1, len(closes)))
        if path <= 1e-12:
            er = 0.0
        else:
            er = abs(net) / path
        up_ok = (not self._require_up) or net > 0.0
        hard = float(er) if up_ok else 0.0
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "efficiency_ratio": er,
                "net_move": net,
                "path_length": path,
                "hard": hard,
                "tilt": self._tilt,
                "require_up": self._require_up,
                "up_ok": up_ok,
                "bars": len(closes) - 1,
            },
        )
