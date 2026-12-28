"""Unit tests for research verify report packaging (no OpenD)."""

from hedge_fund.research.verify import (
    build_verify_report,
    format_verify_report,
    verify_report_dict,
)
from hedge_fund.validation.walk_forward import WalkForwardReport, YearResult


def _wf(beats: list[bool]) -> WalkForwardReport:
    years = []
    for i, beat in enumerate(beats):
        fund = 0.20 if beat else 0.10
        spy = 0.15
        years.append(YearResult(year=2021 + i, fund_return=fund, benchmark_return=spy))
    return WalkForwardReport(years=tuple(years))


def test_build_verify_report_blocks_trailing_return():
    report = build_verify_report(
        challenger_return=0.27,
        incumbent_return=0.28,
        spy_return=0.10,
        challenger_sharpe=1.2,
        challenger_max_dd=0.25,
        challenger_wf=_wf([True] * 5),
        incumbent_wf=_wf([True] * 5),
        challenger_oos_beat_rate=1.0,
        incumbent_oos_beat_rate=1.0,
    )
    assert report.promote is False
    assert "PROMOTE False" in format_verify_report(report)
    d = verify_report_dict(report)
    assert d["promote"] is False
    assert d["challenger_return"] == 0.27


def test_build_verify_report_blocks_wf_regression():
    report = build_verify_report(
        challenger_return=0.30,
        incumbent_return=0.28,
        spy_return=0.10,
        challenger_sharpe=1.3,
        challenger_max_dd=0.25,
        challenger_wf=_wf([True, True, True, True, False]),
        incumbent_wf=_wf([True] * 5),
        challenger_oos_beat_rate=1.0,
        incumbent_oos_beat_rate=1.0,
    )
    assert report.promote is False
    assert report.challenger_wf_beat == 4
    assert report.incumbent_wf_beat == 5


def test_build_verify_report_promotes_when_gates_pass():
    report = build_verify_report(
        challenger_return=0.30,
        incumbent_return=0.28,
        spy_return=0.10,
        challenger_sharpe=1.3,
        challenger_max_dd=0.25,
        challenger_wf=_wf([True] * 5),
        incumbent_wf=_wf([True] * 5),
        challenger_oos_beat_rate=1.0,
        incumbent_oos_beat_rate=1.0,
        artifact="/tmp/x.json",
    )
    assert report.promote is True
    text = format_verify_report(report)
    assert "PROMOTE True" in text
    assert "ARTIFACT /tmp/x.json" in text
