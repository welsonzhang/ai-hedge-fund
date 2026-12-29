"""Unit tests for ResidVolContractModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.resid_vol_contract import ResidVolContractModel


class _Bar:
    def __init__(self, time: str, c: float) -> None:
        self.time = time
        self.open = c
        self.high = c
        self.low = c
        self.close = c
        self.volume = 1_000_000.0


def _series(n: int, step: float, noise: float = 0.0) -> list[_Bar]:
    day0 = date(2024, 1, 1)
    bars = []
    px = 100.0
    for i in range(n):
        bars.append(_Bar((day0 + timedelta(days=i)).isoformat(), px))
        # Early high noise, late low noise → residual vol contraction.
        nscale = noise * (1.2 if i < n // 2 else 0.25)
        nudge = nscale if (i % 2 == 0) else -nscale * 0.5
        px *= 1.0 + step + nudge
    return bars


class _Data:
    def __init__(self, stock: list[_Bar], bench: list[_Bar]) -> None:
        self._stock = stock
        self._bench = bench
        self.as_of = stock[-1].time

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        src = self._bench if ticker == "SPY" else self._stock
        return [b for b in src if start <= b.time[:10] <= end]


def test_resid_vol_contract_emits():
    stock = _series(120, 0.008, noise=0.03)
    bench = _series(120, 0.002, noise=0.008)
    model = ResidVolContractModel(tilt=1.0, max_ratio=2.0, min_mean=-1.0, scale=1.0)
    data = _Data(stock, bench)
    sig = model.predict("AAPL", data.as_of, data)
    assert not sig.metadata.get("abstained"), sig.metadata
    assert "ratio" in sig.metadata
    assert 0.0 <= sig.value <= 1.0


def test_resid_vol_contract_rejects_bad_scale():
    with pytest.raises(ValueError, match="scale"):
        ResidVolContractModel(scale=0)


def test_resid_vol_contract_rejects_short_lookback():
    with pytest.raises(ValueError, match="lookback"):
        ResidVolContractModel(lookback_days=10)
