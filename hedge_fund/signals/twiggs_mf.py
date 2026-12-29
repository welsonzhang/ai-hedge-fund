"""Twiggs Money Flow — OHLC+volume (Futu-safe).

TMF = EMA(volume · TR true-range CLV variant) / EMA(volume). Long when TMF is
*above* a floor, distinct from cmf, mfi, ad_line, and ii.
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


class TwiggsMfModel(QuantModel):
    """Long-only Twiggs Money Flow strength."""

    investment_approach = "long_only"
    horizon_days = 21

    def __init__(
        self,
        *,
        lookback_days: int = 21,
        min_bars: int = 40,
        tilt: float = 0.5,
        min_tmf: float = 0.0,
        scale: float = 0.3,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if lookback_days < 3:
            raise ValueError("lookback_days must be >= 3")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_tmf = min_tmf
        self._scale = scale

    @property
    def name(self) -> str:
        return "twiggs_mf"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._lookback_days + 20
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
        adv = []
        vols = []
        prev_close = float(bars[0].close)
        for b in bars:
            h = float(getattr(b, "high", b.close) or b.close)
            l = float(getattr(b, "low", b.close) or b.close)
            c = float(b.close)
            vol = float(getattr(b, "volume", 0.0) or 0.0)
            # Twiggs: use true high/low vs prior close
            th = max(h, prev_close)
            tl = min(l, prev_close)
            tr = th - tl
            clv = 0.0 if tr < 1e-12 else ((c - tl) - (th - c)) / tr
            adv.append(clv * vol)
            vols.append(vol)
            prev_close = c
        e_adv = _ema(adv, self._lookback_days)
        e_vol = _ema(vols, self._lookback_days)
        if not e_adv or not e_vol or abs(e_vol[-1]) < 1e-12:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "tmf_undefined"},
            )
        tmf = e_adv[-1] / e_vol[-1]
        if tmf < self._min_tmf:
            hard = 0.0
        else:
            hard = min(1.0, (tmf - self._min_tmf) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "tmf": tmf,
                "hard": hard,
                "tilt": self._tilt,
                "min_tmf": self._min_tmf,
                "scale": self._scale,
                "lookback_days": self._lookback_days,
            },
        )
