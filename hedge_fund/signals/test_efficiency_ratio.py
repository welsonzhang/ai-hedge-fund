"""Unit tests for EfficiencyRatioModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.efficiency_ratio import EfficiencyRatioModel


class _Bar:
    def __init__(self, time: str, close: float) -> None:
        self.time = time
        self.close = close


def test_efficiency_ratio_prefers_smooth_uptrend():
    start = date(2024, 1, 1)

    def smooth_up() -> list[_Bar]:
        bars: list[_Bar] = []
        px = 100.0
        for i in range(30):
            px *= 1.01
            bars.append(_Bar((start + timedelta(days=i)).isoformat(), px))
        return bars

    def choppy() -> list[_Bar]:
        bars: list[_Bar] = []
        px = 100.0
        for i in range(30):
            px *= 1.05 if i % 2 == 0 else 0.95
            bars.append(_Bar((start + timedelta(days=i)).isoformat(), px))
        return bars

    class Data:
        def __init__(self):
            self._series = {"SMOOTH": smooth_up(), "CHOP": choppy()}
            self.as_of = (start + timedelta(days=29)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    model = EfficiencyRatioModel(lookback_days=20, min_bars=15, tilt=1.0)
    data = Data()
    smooth = model.predict("SMOOTH", data.as_of, data)
    chop = model.predict("CHOP", data.as_of, data)
    assert smooth.metadata["efficiency_ratio"] > chop.metadata["efficiency_ratio"]
    assert smooth.value > chop.value


def test_efficiency_ratio_require_up_zeros_down_trends():
    start = date(2024, 1, 1)

    def down() -> list[_Bar]:
        bars: list[_Bar] = []
        px = 100.0
        for i in range(30):
            px *= 0.99
            bars.append(_Bar((start + timedelta(days=i)).isoformat(), px))
        return bars

    class Data:
        def __init__(self):
            self._series = {"DOWN": down()}
            self.as_of = (start + timedelta(days=29)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    gated = EfficiencyRatioModel(lookback_days=20, min_bars=15, tilt=1.0, require_up=True)
    ungated = EfficiencyRatioModel(lookback_days=20, min_bars=15, tilt=1.0, require_up=False)
    data = Data()
    assert gated.predict("DOWN", data.as_of, data).value == 0.0
    assert ungated.predict("DOWN", data.as_of, data).value > 0.0


def test_efficiency_ratio_rejects_bad_lookback():
    with pytest.raises(ValueError, match="lookback"):
        EfficiencyRatioModel(lookback_days=1)
