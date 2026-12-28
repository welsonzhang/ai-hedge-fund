"""Quality screener ranks PIT financial metrics only."""

from __future__ import annotations

from hedge_fund.data.models import FinancialMetrics
from hedge_fund.signals.quality_screener import QualityCandidate, screen_quality


class FakeFD:
    def __init__(self, rows):
        self._rows = rows
        self.calls: list[tuple] = []

    def get_financial_metrics(self, ticker, end_date, period="ttm", limit=10):
        self.calls.append((ticker, end_date, period, limit))
        return self._rows.get(ticker, [])


def _m(
    ticker: str,
    *,
    roe: float | None = None,
    pe: float | None = None,
    net_margin: float | None = None,
    eps: float | None = None,
    revenue_growth: float | None = None,
    report_period: str = "2024-12-31",
) -> FinancialMetrics:
    return FinancialMetrics(
        ticker=ticker,
        report_period=report_period,
        period="annual",
        return_on_equity=roe,
        price_to_earnings_ratio=pe,
        net_margin=net_margin,
        earnings_per_share=eps,
        revenue_growth=revenue_growth,
    )


def test_screen_ranks_and_limits_top_n():
    fd = FakeFD(
        {
            "AAA": [_m("AAA", roe=0.10)],
            "BBB": [_m("BBB", roe=0.30)],
            "CCC": [_m("CCC", roe=0.20)],
        }
    )
    out = screen_quality(fd, ["AAA", "BBB", "CCC"], "2024-06-30", top_n=2)
    assert len(out) == 2
    assert [c.ticker for c in out] == ["BBB", "CCC"]
    assert out[0].score == 0.30
    assert isinstance(out[0], QualityCandidate)
    assert out[0].metrics.get("return_on_equity") == 0.30
    for call in fd.calls:
        assert call[2] == "annual"
        assert call[3] == 4


def test_screen_drops_pe_above_cap_when_present():
    fd = FakeFD(
        {
            "CHEAP": [_m("CHEAP", roe=0.15, pe=40.0)],
            "RICH": [_m("RICH", roe=0.40, pe=120.0)],
        }
    )
    out = screen_quality(fd, ["CHEAP", "RICH"], "2024-06-30", top_n=20, pe_cap=80.0)
    assert [c.ticker for c in out] == ["CHEAP"]


def test_screen_excludes_negative_earnings_proxy():
    fd = FakeFD(
        {
            "BAD": [_m("BAD", net_margin=-0.05, eps=-1.0)],
            "GOOD": [_m("GOOD", net_margin=0.12, eps=2.0)],
        }
    )
    out = screen_quality(fd, ["BAD", "GOOD"], "2024-06-30", top_n=20)
    assert [c.ticker for c in out] == ["GOOD"]
    assert out[0].score == 0.12


def test_screen_fallback_score_without_roe():
    fd = FakeFD(
        {
            "X": [_m("X", net_margin=0.10, revenue_growth=0.20)],
            "Y": [_m("Y", net_margin=0.08, revenue_growth=0.04)],
        }
    )
    out = screen_quality(fd, ["X", "Y"], "2024-06-30", top_n=20)
    assert [c.ticker for c in out] == ["X", "Y"]
    assert out[0].score > out[1].score


def test_pe_cap_none_disables_filter():
    fd = FakeFD({"RICH": [_m("RICH", roe=0.20, pe=200.0)]})
    out = screen_quality(fd, ["RICH"], "2024-06-30", pe_cap=None)
    assert len(out) == 1