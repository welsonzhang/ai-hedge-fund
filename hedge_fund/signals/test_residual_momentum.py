"""Unit tests for ResidualMomentumModel."""

from __future__ import annotations

from datetime import date, timedelta

from hedge_fund.signals.residual_momentum import ResidualMomentumModel


class _Bar:
    def __init__(self, time: str, close: float, volume: int = 1_000_000) -> None:
        self.time = time
        self.close = close
        self.volume = volume


def _dated_path(start_px: float, *, n: int, end_ret: float, start: date) -> list[_Bar]:
    bars: list[_Bar] = []
    for i in range(n):
        d = (start + timedelta(days=i)).isoformat()
        px = start_px if i < n - 1 else start_px * (1.0 + end_ret)
        bars.append(_Bar(d, px))
    return bars


class _Prices:
    def __init__(self) -> None:
        start = date(2024, 1, 1)
        self._series = {
            "SPY": _dated_path(100.0, n=130, end_ret=+0.10, start=start),
            "AAPL": _dated_path(100.0, n=130, end_ret=-0.05, start=start),  # lag
            "MSFT": _dated_path(100.0, n=130, end_ret=+0.30, start=start),  # lead
        }
        self.as_of = (start + timedelta(days=129)).isoformat()

    def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
        return [b for b in self._series[ticker] if start <= b.time[:10] <= end]


def test_residual_momentum_overweights_leader_vs_spy():
    model = ResidualMomentumModel(lookback_days=120, min_bars=40, tilt=1.0, scale=0.20)
    data = _Prices()
    lead = model.predict("MSFT", data.as_of, data)
    lag = model.predict("AAPL", data.as_of, data)
    assert lead.value > lag.value
    assert lead.metadata["residual"] > 0
    assert lag.value == 0.0


def test_residual_momentum_ew_floor():
    model = ResidualMomentumModel(lookback_days=120, min_bars=40, tilt=0.5, scale=0.20)
    data = _Prices()
    lag = model.predict("AAPL", data.as_of, data)
    assert lag.value == 0.5


def test_residual_momentum_abstains_without_bars():
    class Empty:
        def get_prices(self, *a, **k):
            return []

    model = ResidualMomentumModel(lookback_days=120, min_bars=40)
    sig = model.predict("AAPL", "2024-05-01", Empty())
    assert sig.metadata.get("abstained") is True


def test_residual_momentum_inv_vol_scales_hard():
    """Calm leader gets a higher vol_factor than a noisy one (same residual sign)."""
    start = date(2024, 1, 1)

    def path(end_ret: float, noise: float) -> list[_Bar]:
        bars: list[_Bar] = []
        px = 100.0
        for i in range(130):
            d = (start + timedelta(days=i)).isoformat()
            if i < 129:
                px *= 1.0 + (noise if i % 2 == 0 else -noise)
            else:
                px = 100.0 * (1.0 + end_ret)
            bars.append(_Bar(d, px))
        return bars

    class Data:
        def __init__(self):
            self._series = {
                "SPY": path(+0.05, 0.001),
                "CALM": path(+0.25, 0.001),
                "NOISY": path(+0.25, 0.05),
            }
            self.as_of = (start + timedelta(days=129)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    model = ResidualMomentumModel(lookback_days=120, min_bars=40, tilt=1.0, inv_vol_ref=0.20)
    data = Data()
    calm = model.predict("CALM", data.as_of, data)
    noisy = model.predict("NOISY", data.as_of, data)
    assert calm.metadata["vol_factor"] >= noisy.metadata["vol_factor"]
    assert calm.value >= noisy.value



def test_residual_momentum_accepts_qqq_benchmark():
    model = ResidualMomentumModel(lookback_days=120, min_bars=40, tilt=1.0, benchmark="QQQ")
    assert model._benchmark == "QQQ"


def test_residual_momentum_ewm_weights_recent_outperformance():
    """A late surge beats an early surge under short half-life EWM."""
    start = date(2024, 1, 1)

    def path(early_ret: float, late_ret: float) -> list[_Bar]:
        bars: list[_Bar] = []
        px = 100.0
        for i in range(130):
            d = (start + timedelta(days=i)).isoformat()
            if i == 40:
                px *= 1.0 + early_ret
            elif i == 120:
                px *= 1.0 + late_ret
            bars.append(_Bar(d, px))
        return bars

    class Data:
        def __init__(self):
            self._series = {
                "SPY": path(0.0, 0.0),
                "EARLY": path(+0.40, 0.0),
                "LATE": path(0.0, +0.40),
            }
            self.as_of = (start + timedelta(days=129)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    simple = ResidualMomentumModel(lookback_days=120, min_bars=40, tilt=1.0, scale=0.20)
    ewm = ResidualMomentumModel(
        lookback_days=120, min_bars=40, tilt=1.0, scale=0.20, halflife_days=20
    )
    data = Data()
    # Simple total return treats early/late the same; EWM prefers LATE.
    assert abs(simple.predict("EARLY", data.as_of, data).metadata["residual"]
               - simple.predict("LATE", data.as_of, data).metadata["residual"]) < 1e-9
    late = ewm.predict("LATE", data.as_of, data)
    early = ewm.predict("EARLY", data.as_of, data)
    assert late.metadata["residual"] > early.metadata["residual"]
    assert late.metadata["halflife_days"] == 20
    assert late.value >= early.value


def test_residual_momentum_rejects_nonpositive_halflife():
    import pytest

    with pytest.raises(ValueError, match="halflife"):
        ResidualMomentumModel(halflife_days=0)


def test_residual_momentum_confirm_days_requires_sustained_lead():
    """confirm_days>1 zeros hard conviction unless residual stays positive."""
    import pytest

    with pytest.raises(ValueError, match="confirm_days"):
        ResidualMomentumModel(confirm_days=0)

    start = date(2024, 1, 1)

    def path(rets: list[float]) -> list[_Bar]:
        bars: list[_Bar] = []
        px = 100.0
        for i, r in enumerate(rets):
            px *= 1.0 + r
            bars.append(_Bar((start + timedelta(days=i)).isoformat(), px))
        return bars

    # 50 flat days then a one-day spike vs flat SPY → residual positive only at end.
    n = 50
    spy = path([0.0] * n)
    # lag most of the window, then one big outperformance day
    aapl_rets = [-0.001] * (n - 1) + [0.15]
    aapl = path(aapl_rets)

    class Data:
        def __init__(self):
            self._series = {"SPY": spy, "AAPL": aapl}
            self.as_of = (start + timedelta(days=n - 1)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    data = Data()
    plain = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, confirm_days=1
    )
    sticky = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, confirm_days=5
    )
    assert plain.predict("AAPL", data.as_of, data).value > 0.0
    assert sticky.predict("AAPL", data.as_of, data).value == 0.0
    assert sticky.predict("AAPL", data.as_of, data).metadata["confirmed"] is False


def test_residual_momentum_skip_days_excludes_recent_reversal():
    """skip_days>0 forms residual ending before the most recent sessions."""
    import pytest

    with pytest.raises(ValueError, match="skip_days"):
        ResidualMomentumModel(skip_days=-1)

    start = date(2024, 1, 1)

    def path(rets: list[float]) -> list[_Bar]:
        bars: list[_Bar] = []
        px = 100.0
        for i, r in enumerate(rets):
            px *= 1.0 + r
            bars.append(_Bar((start + timedelta(days=i)).isoformat(), px))
        return bars

    # 40 sessions: lead for most of the window, then crash in the last 5 days.
    n = 45
    spy = path([0.0] * n)
    lead_then_crash = [0.005] * (n - 5) + [-0.08] * 5
    aapl = path(lead_then_crash)

    class Data:
        def __init__(self):
            self._series = {"SPY": spy, "AAPL": aapl}
            self.as_of = (start + timedelta(days=n - 1)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    data = Data()
    noskip = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, skip_days=0
    )
    skipped = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, skip_days=5
    )
    # Recent crash pulls noskip residual down; skip restores the lead window.
    assert skipped.predict("AAPL", data.as_of, data).metadata["residual"] > noskip.predict(
        "AAPL", data.as_of, data
    ).metadata["residual"]
    assert skipped.predict("AAPL", data.as_of, data).metadata["skip_days"] == 5
    assert skipped.predict("AAPL", data.as_of, data).value > 0.0


def test_residual_momentum_require_abs_positive_gates_relative_only_winners():
    """Dual-momentum gate zeros names that beat SPY while absolute return is negative."""
    start = date(2024, 1, 1)

    def path(rets: list[float]) -> list[_Bar]:
        bars: list[_Bar] = []
        px = 100.0
        for i, r in enumerate(rets):
            px *= 1.0 + r
            bars.append(_Bar((start + timedelta(days=i)).isoformat(), px))
        return bars

    n = 50
    # SPY crashes hard; AAPL falls less → positive residual, negative absolute.
    spy = path([-0.01] * n)
    aapl = path([-0.002] * n)

    class Data:
        def __init__(self):
            self._series = {"SPY": spy, "AAPL": aapl}
            self.as_of = (start + timedelta(days=n - 1)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    data = Data()
    plain = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, require_abs_positive=False
    )
    gated = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, require_abs_positive=True
    )
    assert plain.predict("AAPL", data.as_of, data).metadata["residual"] > 0.0
    assert plain.predict("AAPL", data.as_of, data).value > 0.0
    assert gated.predict("AAPL", data.as_of, data).metadata["abs_ok"] is False
    assert gated.predict("AAPL", data.as_of, data).value == 0.0


def test_residual_momentum_min_efficiency_ratio_filters_choppy_leaders():
    """ER floor zeros a residual leader whose path is too noisy."""
    import pytest

    with pytest.raises(ValueError, match="min_efficiency_ratio"):
        ResidualMomentumModel(min_efficiency_ratio=1.5)

    start = date(2024, 1, 1)

    def path(rets: list[float]) -> list[_Bar]:
        bars: list[_Bar] = []
        px = 100.0
        for i, r in enumerate(rets):
            px *= 1.0 + r
            bars.append(_Bar((start + timedelta(days=i)).isoformat(), px))
        return bars

    n = 50
    spy = path([0.0] * n)
    # Choppy outperformance: big up/down but ends ahead of flat SPY.
    chop = []
    for i in range(n):
        chop.append(0.04 if i % 2 == 0 else -0.03)
    aapl = path(chop)

    class Data:
        def __init__(self):
            self._series = {"SPY": spy, "AAPL": aapl}
            self.as_of = (start + timedelta(days=n - 1)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    data = Data()
    plain = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20
    )
    gated = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, min_efficiency_ratio=0.50
    )
    assert plain.predict("AAPL", data.as_of, data).metadata["residual"] > 0.0
    assert plain.predict("AAPL", data.as_of, data).value > 0.0
    assert gated.predict("AAPL", data.as_of, data).metadata["er_ok"] is False
    assert gated.predict("AAPL", data.as_of, data).value == 0.0


def test_residual_momentum_min_rel_volume_requires_volume_thrust():
    """Volume confirmation zeros a leader when the last bar is quiet."""
    import pytest

    with pytest.raises(ValueError, match="min_rel_volume"):
        ResidualMomentumModel(min_rel_volume=0)

    start = date(2024, 1, 1)

    def path(end_ret: float, *, last_vol: int) -> list[_Bar]:
        bars: list[_Bar] = []
        for i in range(50):
            d = (start + timedelta(days=i)).isoformat()
            px = 100.0 if i < 49 else 100.0 * (1.0 + end_ret)
            vol = last_vol if i == 49 else 1_000_000
            bars.append(_Bar(d, px, volume=vol))
        return bars

    class Data:
        def __init__(self):
            self._series = {
                "SPY": path(+0.05, last_vol=1_000_000),
                "AAPL": path(+0.30, last_vol=100_000),  # quiet finish
            }
            self.as_of = (start + timedelta(days=49)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    data = Data()
    plain = ResidualMomentumModel(lookback_days=40, min_bars=20, tilt=1.0, scale=0.20)
    gated = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, min_rel_volume=1.0
    )
    assert plain.predict("AAPL", data.as_of, data).value > 0.0
    assert gated.predict("AAPL", data.as_of, data).metadata["vol_ok"] is False
    assert gated.predict("AAPL", data.as_of, data).value == 0.0


def test_residual_momentum_min_avg_clv_requires_buying_pressure():
    """CLV floor zeros a leader whose closes sit at the lows."""
    import pytest

    with pytest.raises(ValueError, match="min_avg_clv"):
        ResidualMomentumModel(min_avg_clv=2.0)

    start = date(2024, 1, 1)

    class HLBar:
        def __init__(self, time: str, close: float, *, high: float, low: float) -> None:
            self.time = time
            self.close = close
            self.high = high
            self.low = low
            self.volume = 1_000_000

    def path(end_ret: float, *, close_at_low: bool) -> list:
        bars = []
        for i in range(50):
            d = (start + timedelta(days=i)).isoformat()
            px = 100.0 if i < 49 else 100.0 * (1.0 + end_ret)
            if close_at_low:
                bars.append(HLBar(d, px, high=px + 2.0, low=px))
            else:
                bars.append(HLBar(d, px, high=px, low=px - 2.0))
        return bars

    class Data:
        def __init__(self):
            self._series = {
                "SPY": path(+0.05, close_at_low=False),
                "AAPL": path(+0.30, close_at_low=True),
            }
            self.as_of = (start + timedelta(days=49)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    data = Data()
    plain = ResidualMomentumModel(lookback_days=40, min_bars=20, tilt=1.0, scale=0.20)
    gated = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, min_avg_clv=0.0, clv_lookback=5
    )
    assert plain.predict("AAPL", data.as_of, data).value > 0.0
    assert gated.predict("AAPL", data.as_of, data).metadata["clv_ok"] is False
    assert gated.predict("AAPL", data.as_of, data).value == 0.0


def test_residual_momentum_max_avg_upper_wick_requires_acceptance():
    """Upper-wick ceiling zeros a leader with long rejection wicks."""
    import pytest

    with pytest.raises(ValueError, match="max_avg_upper_wick"):
        ResidualMomentumModel(max_avg_upper_wick=0)

    start = date(2024, 1, 1)

    class OHLCBar:
        def __init__(self, time: str, close: float, *, high: float, low: float, open: float) -> None:
            self.time = time
            self.close = close
            self.high = high
            self.low = low
            self.open = open
            self.volume = 1_000_000

    def path(end_ret: float, *, reject: bool) -> list:
        bars = []
        for i in range(50):
            d = (start + timedelta(days=i)).isoformat()
            px = 100.0 if i < 49 else 100.0 * (1.0 + end_ret)
            if reject:
                bars.append(OHLCBar(d, px, open=px, high=px + 5.0, low=px - 0.5))
            else:
                bars.append(OHLCBar(d, px, open=px - 0.5, high=px + 0.2, low=px - 1.0))
        return bars

    class Data:
        def __init__(self):
            self._series = {
                "SPY": path(+0.05, reject=False),
                "AAPL": path(+0.30, reject=True),
            }
            self.as_of = (start + timedelta(days=49)).isoformat()

        def get_prices(self, ticker, start, end, interval="day", interval_multiplier=1):
            return [b for b in self._series[ticker] if start <= b.time[:10] <= end]

    data = Data()
    plain = ResidualMomentumModel(lookback_days=40, min_bars=20, tilt=1.0, scale=0.20)
    gated = ResidualMomentumModel(
        lookback_days=40, min_bars=20, tilt=1.0, scale=0.20, max_avg_upper_wick=0.25, clv_lookback=5
    )
    assert plain.predict("AAPL", data.as_of, data).value > 0.0
    assert gated.predict("AAPL", data.as_of, data).metadata["upper_ok"] is False
    assert gated.predict("AAPL", data.as_of, data).value == 0.0
