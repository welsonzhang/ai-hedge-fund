"""Unit tests for DonchianModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.donchian import DonchianModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.close = close


def test_donchian_prefers_names_near_lookback_high():
    start = date(2024, 1, 1)

    def path(end_px: float) -> list[_Bar]:
        bars: list[_Bar] = []
        for i in range(60):
            # Peak at 110 mid-window; end_px controls proximity.
            px = 100.0 + min(i, 30) * (10.0 / 30.0)
            if i == 59:
                px = end_px
            bars.append(_Bar((start + timedelta(days=i)).isoformat(), px))
        return bars

    class Data:
        def __init__(self):
            self._series = {"NEAR": path(109.0), "FAR": path(95.0)}
            self.as_of = (start + timedelta(days=59)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    model = DonchianModel(lookback_days=55, min_bars=40, tilt=1.0, soft_floor=0.90)
    data = Data()
    near = model.predict("NEAR", data.as_of, data)
    far = model.predict("FAR", data.as_of, data)
    assert near.value > far.value
    assert far.value == 0.0
    assert near.metadata["proximity"] > far.metadata["proximity"]


def test_donchian_rejects_bad_params():
    with pytest.raises(ValueError, match="soft_floor"):
        DonchianModel(soft_floor=1.0)
    with pytest.raises(ValueError, match="lookback"):
        DonchianModel(lookback_days=1)


def test_donchian_abstains_without_bars():
    class Empty:
        def get_prices(self, *a, **k):
            return []

    sig = DonchianModel().predict("AAPL", "2024-05-01", Empty())
    assert sig.metadata.get("abstained") is True
