"""Unit tests for RelativeVolumeModel."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from hedge_fund.signals.relative_volume import RelativeVolumeModel


class _Bar:
    def __init__(self, time: str, close: float, volume: int) -> None:
        self.time = time
        self.close = close
        self.volume = volume


def test_relative_volume_fires_on_up_thrust():
    start = date(2024, 1, 1)

    def path(*, last_vol: int, end_px: float) -> list[_Bar]:
        bars: list[_Bar] = []
        for i in range(25):
            px = 100.0 if i < 24 else end_px
            vol = 1_000_000 if i < 24 else last_vol
            bars.append(_Bar((start + timedelta(days=i)).isoformat(), px, vol))
        return bars

    class Data:
        def __init__(self):
            self._series = {
                "THRUST": path(last_vol=3_000_000, end_px=110.0),
                "QUIET": path(last_vol=500_000, end_px=110.0),
            }
            self.as_of = (start + timedelta(days=24)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    model = RelativeVolumeModel(lookback_days=20, min_bars=15, tilt=1.0, min_rel_volume=1.5)
    data = Data()
    thrust = model.predict("THRUST", data.as_of, data)
    quiet = model.predict("QUIET", data.as_of, data)
    assert thrust.value > quiet.value
    assert quiet.value == 0.0


def test_relative_volume_rejects_bad_params():
    with pytest.raises(ValueError, match="min_rel_volume"):
        RelativeVolumeModel(min_rel_volume=0)
    with pytest.raises(ValueError, match="lookback"):
        RelativeVolumeModel(lookback_days=1)
