"""Know Sure Thing (KST) — OHLC only (Futu-safe).

KST = weighted sum of four SMA-smoothed ROCs (classic Martin Pring stack).
Long when KST is *above* a floor. Distinct from raw roc, Coppock (dual-ROC
WMA), and TRIX (triple-EMA ROC).
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel


def _sma(values: list[float], span: int) -> float:
    window = values[-span:]
    return sum(window) / len(window)


def _roc_series(closes: list[float], period: int) -> list[float]:
    out: list[float] = []
    for i in range(period, len(closes)):
        base = closes[i - period]
        if base <= 1e-12:
            continue
        out.append(closes[i] / base - 1.0)
    return out


class KstModel(QuantModel):
    """Long-only Know Sure Thing strength."""

    investment_approach = "long_only"
    horizon_days = 40

    def __init__(
        self,
        *,
        roc1: int = 10,
        roc2: int = 15,
        roc3: int = 20,
        roc4: int = 30,
        sma1: int = 10,
        sma2: int = 10,
        sma3: int = 10,
        sma4: int = 15,
        min_bars: int = 60,
        tilt: float = 0.5,
        min_kst: float = 0.0,
        scale: float = 0.05,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        periods = (roc1, roc2, roc3, roc4)
        smas = (sma1, sma2, sma3, sma4)
        if any(p < 2 for p in periods) or any(s < 2 for s in smas):
            raise ValueError("roc/sma periods must be >= 2")
        if not (roc1 < roc2 < roc3 < roc4):
            raise ValueError("need roc1 < roc2 < roc3 < roc4")
        if scale <= 0:
            raise ValueError("scale must be positive")
        self._rocs = periods
        self._smas = smas
        self._min_bars = min_bars
        self._tilt = tilt
        self._min_kst = min_kst
        self._scale = scale

    @property
    def name(self) -> str:
        return "kst"

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        need = self._rocs[-1] + self._smas[-1] + 5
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
        if any(c <= 0 for c in closes):
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "bad_price"},
            )
        weights = (1.0, 2.0, 3.0, 4.0)
        components: list[float] = []
        for roc_p, sma_p in zip(self._rocs, self._smas):
            series = _roc_series(closes, roc_p)
            if len(series) < sma_p:
                return Signal(
                    model_name=self.name,
                    ticker=ticker,
                    date=date,
                    value=0.0,
                    metadata={"abstained": True, "reason": "short_roc"},
                )
            components.append(_sma(series, sma_p))
        kst = sum(w * c for w, c in zip(weights, components))
        if kst < self._min_kst:
            hard = 0.0
        else:
            hard = min(1.0, (kst - self._min_kst) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "kst": kst,
                "components": components,
                "hard": hard,
                "tilt": self._tilt,
                "min_kst": self._min_kst,
                "scale": self._scale,
                "rocs": list(self._rocs),
                "smas": list(self._smas),
            },
        )
