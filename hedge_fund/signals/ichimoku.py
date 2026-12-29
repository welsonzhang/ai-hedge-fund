"""Ichimoku Tenkan−Kijun — OHLC only (Futu-safe).

Tenkan = (HH+LL)/2 over conversion period; Kijun over base period.
Long when (Tenkan−Kijun)/price is *above* a floor (bullish TK cross
strength), distinct from ema_spread (EMA gap) and donchian (channel break).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


class IchimokuModel(QuantModel):
    """Long-only Ichimoku Tenkan−Kijun strength."""

    investment_approach = "long_only"
    horizon_days = 26

    def __init__(
        self,
        *,
        tenkan_days: int = 9,
        kijun_days: int = 26,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_spread: float = 0.0,
        scale: float = 0.03,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if tenkan_days < 2 or kijun_days <= tenkan_days:
            raise ValueError("need 2 <= tenkan_days < kijun_days")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._tenkan_days = tenkan_days
        self._kijun_days = kijun_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_spread = min_spread
        self._scale = scale

    @property
    def name(self) -> str:
        return "ichimoku"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._kijun_days + 5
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
        highs = [float(getattr(b, "high", b.close) or b.close) for b in bars]
        lows = [float(getattr(b, "low", b.close) or b.close) for b in bars]
        close = float(bars[-1].close)
        if any(x <= 0 for x in highs + lows) or close <= 0:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )

        def _mid(period: int) -> float:
            w_h = highs[-period:]
            w_l = lows[-period:]
            return 0.5 * (max(w_h) + min(w_l))

        tenkan = _mid(self._tenkan_days)
        kijun = _mid(self._kijun_days)
        spread = (tenkan - kijun) / close
        if spread < self._min_spread:
            hard = 0.0
        else:
            hard = min(1.0, (spread - self._min_spread) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "tenkan": tenkan,
                "kijun": kijun,
                "spread": spread,
                "hard": hard,
                "tilt": self._tilt,
                "min_spread": self._min_spread,
                "scale": self._scale,
                "tenkan_days": self._tenkan_days,
                "kijun_days": self._kijun_days,
            },
        )
