"""Klinger Volume Oscillator — OHLC+volume (Futu-safe).

KVO = EMA(VF, fast) − EMA(VF, slow); VF = volume · |2·((H+L+C)/3 − prev_tp)
/ ((H+L+C)/3 + prev_tp)| · sign(tp−prev_tp) · 100. Long when KVO is *above*
a floor (volume-force accumulation), distinct from OBV, II, force_index, and
chaikin_osc.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _ema(vals: list[float], span: int) -> list[float]:
    if not vals:
        return []
    alpha = 2.0 / (span + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha * v + (1.0 - alpha) * out[-1])
    return out


class KlingerModel(QuantModel):
    """Long-only Klinger Volume Oscillator strength."""

    investment_approach = "long_only"
    horizon_days = 34

    def __init__(
        self,
        *,
        fast_days: int = 34,
        slow_days: int = 55,
        min_bars: int = 80,
        tilt: float = 0.5,
        min_kvo: float = 0.0,
        scale: float = 1e7,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if fast_days < 2 or slow_days <= fast_days:
            raise ValueError("invalid ema spans")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._fast_days = fast_days
        self._slow_days = slow_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_kvo = min_kvo
        self._scale = scale

    @property
    def name(self) -> str:
        return "klinger"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._slow_days + 20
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
        vfs: list[float] = []
        prev_tp = None
        trend = 0
        for b in bars:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            v = float(getattr(b, "volume", 0) or 0)
            tp = (h + l + c) / 3.0
            if prev_tp is None:
                prev_tp = tp
                vfs.append(0.0)
                continue
            if tp > prev_tp:
                trend = 1
            elif tp < prev_tp:
                trend = -1
            dm = abs(2.0 * (tp - prev_tp) / (tp + prev_tp)) if (tp + prev_tp) > 1e-12 else 0.0
            # Classic uses |2*dm/(H+L)| style; keep bounded volume force
            cm = abs(tp - prev_tp)
            if cm < 1e-12:
                vf = 0.0
            else:
                vf = v * abs(2.0 * (tp - prev_tp) / (abs(tp) + abs(prev_tp) + 1e-12)) * trend * 100.0
            vfs.append(vf)
            prev_tp = tp
            _ = dm  # silence unused in some paths
        fast = _ema(vfs, self._fast_days)
        slow = _ema(vfs, self._slow_days)
        if not fast or not slow:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "kvo_undefined"},
            )
        kvo = fast[-1] - slow[-1]
        if kvo < self._min_kvo:
            hard = 0.0
        else:
            hard = min(1.0, (kvo - self._min_kvo) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "kvo": kvo,
                "hard": hard,
                "tilt": self._tilt,
                "min_kvo": self._min_kvo,
                "scale": self._scale,
                "fast_days": self._fast_days,
                "slow_days": self._slow_days,
            },
        )
