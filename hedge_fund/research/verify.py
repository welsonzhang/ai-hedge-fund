"""Challenger-vs-champion 5y verify for RSI cycles.

Educational / research only — never deploys or places trades. Runs a full-sample
backtest, calendar walk-forward, CPCV OOS beat-rate, and `should_flip_champion`.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from hedge_fund.validation.walk_forward import WalkForwardReport, should_flip_champion


@dataclass(frozen=True)
class YearRow:
    year: int
    fund_return: float
    benchmark_return: float
    beat: bool
    partial: bool = False


@dataclass(frozen=True)
class VerifyReport:
    challenger_return: float
    incumbent_return: float
    spy_return: float
    challenger_sharpe: float
    challenger_max_dd: float
    challenger_wf_beat: int
    challenger_wf_years: int
    incumbent_wf_beat: int
    incumbent_wf_years: int
    challenger_oos_beat_rate: float
    incumbent_oos_beat_rate: float
    promote: bool
    years: tuple[YearRow, ...] = ()
    artifact: str | None = None
    challenger_path: str | None = None
    incumbent_path: str | None = None


def format_verify_report(report: VerifyReport) -> str:
    """Human-readable summary for the research CLI."""
    wf_c = f"{report.challenger_wf_beat}/{report.challenger_wf_years}"
    wf_m = f"{report.incumbent_wf_beat}/{report.incumbent_wf_years}"
    lines = [
        f"challenger  fund={report.challenger_return:+.1%} sharpe={report.challenger_sharpe:.2f} "
        f"dd={report.challenger_max_dd:.1%}",
        f"champion    fund={report.incumbent_return:+.1%}",
        f"spy         {report.spy_return:+.1%}",
        f"WF challenger {wf_c}  champ {wf_m}",
        f"OOS beat-rate challenger {report.challenger_oos_beat_rate:.0%}  "
        f"champ {report.incumbent_oos_beat_rate:.0%}",
        f"PROMOTE {report.promote}",
    ]
    for y in report.years:
        flag = " partial" if y.partial else ""
        lines.append(
            f"  {y.year}: fund={y.fund_return:+.1%} spy={y.benchmark_return:+.1%} "
            f"beat={y.beat}{flag}"
        )
    if report.artifact:
        lines.append(f"ARTIFACT {report.artifact}")
    return "\n".join(lines)


def verify_report_dict(report: VerifyReport) -> dict[str, Any]:
    return asdict(report)


def build_verify_report(
    *,
    challenger_return: float,
    incumbent_return: float,
    spy_return: float,
    challenger_sharpe: float,
    challenger_max_dd: float,
    challenger_wf: WalkForwardReport,
    incumbent_wf: WalkForwardReport,
    challenger_oos_beat_rate: float,
    incumbent_oos_beat_rate: float,
    challenger_path: str | None = None,
    incumbent_path: str | None = None,
    artifact: str | None = None,
) -> VerifyReport:
    """Package metrics + flip gate into a VerifyReport (no I/O)."""
    promote = should_flip_champion(
        challenger_wf=challenger_wf,
        incumbent_wf=incumbent_wf,
        challenger_oos_beat_rate=challenger_oos_beat_rate,
        incumbent_oos_beat_rate=incumbent_oos_beat_rate,
        challenger_total_return=challenger_return,
        incumbent_total_return=incumbent_return,
    )
    years = tuple(
        YearRow(
            year=y.year,
            fund_return=y.fund_return,
            benchmark_return=y.benchmark_return,
            beat=y.beat_benchmark,
            partial=y.partial,
        )
        for y in challenger_wf.years
    )
    return VerifyReport(
        challenger_return=challenger_return,
        incumbent_return=incumbent_return,
        spy_return=spy_return,
        challenger_sharpe=challenger_sharpe,
        challenger_max_dd=challenger_max_dd,
        challenger_wf_beat=challenger_wf.n_beat,
        challenger_wf_years=challenger_wf.n_years,
        incumbent_wf_beat=incumbent_wf.n_beat,
        incumbent_wf_years=incumbent_wf.n_years,
        challenger_oos_beat_rate=challenger_oos_beat_rate,
        incumbent_oos_beat_rate=incumbent_oos_beat_rate,
        promote=promote,
        years=years,
        artifact=artifact,
        challenger_path=challenger_path,
        incumbent_path=incumbent_path,
    )


def run_verify(
    *,
    challenger_mandate: Path,
    incumbent_mandate: Path,
    universe: Sequence[str],
    data,
    start: str = "2021-01-01",
    end: str = "2025-12-31",
    artifact_dir: Path | None = None,
    artifact_slug: str | None = None,
) -> VerifyReport:
    """Full-sample + WF + CPCV gate. Requires a live data client (Futu)."""
    from hedge_fund.backtesting import backtest_fund
    from hedge_fund.fund import Fund, load_spec
    from hedge_fund.validation.gate import TrialCurve, run_validation_gate
    from hedge_fund.validation.walk_forward import walk_forward_calendar

    chal = Path(challenger_mandate)
    champ = Path(incumbent_mandate)
    uni = list(universe)
    r_c = backtest_fund(Fund(load_spec(chal), blind=True), start, end, data, uni)
    r_m = backtest_fund(Fund(load_spec(champ), blind=True), start, end, data, uni)

    def run_c(s: str, e: str):
        rr = backtest_fund(Fund(load_spec(chal), blind=True), s, e, data, uni)
        return rr.metrics.total_return_pct, rr.metrics.benchmark_return_pct

    def run_m(s: str, e: str):
        rr = backtest_fund(Fund(load_spec(champ), blind=True), s, e, data, uni)
        return rr.metrics.total_return_pct, rr.metrics.benchmark_return_pct

    wf_c = walk_forward_calendar(run_c, start=start, end=end)
    wf_m = walk_forward_calendar(run_m, start=start, end=end)
    n = min(len(r_c.nav), len(r_m.nav))
    trials = [
        TrialCurve("champ", list(r_m.nav)[:n], list(r_m.benchmark_nav)[:n]),
        TrialCurve("chal", list(r_c.nav)[:n], list(r_c.benchmark_nav)[:n]),
    ]
    g_c = run_validation_gate(trials, champion="chal")
    g_m = run_validation_gate(trials, champion="champ")

    artifact_path: str | None = None
    if artifact_dir is not None:
        artifact_dir = Path(artifact_dir)
        artifact_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        slug = artifact_slug or chal.stem
        path = artifact_dir / f"{slug}-5y-{stamp}.json"
        # write after report so flip is included
        report = build_verify_report(
            challenger_return=r_c.metrics.total_return_pct,
            incumbent_return=r_m.metrics.total_return_pct,
            spy_return=r_c.metrics.benchmark_return_pct,
            challenger_sharpe=r_c.metrics.sharpe_ratio,
            challenger_max_dd=r_c.metrics.max_drawdown_pct,
            challenger_wf=wf_c,
            incumbent_wf=wf_m,
            challenger_oos_beat_rate=g_c.champion_oos_beat_rate,
            incumbent_oos_beat_rate=g_m.champion_oos_beat_rate,
            challenger_path=str(chal),
            incumbent_path=str(champ),
            artifact=str(path),
        )
        payload = verify_report_dict(report)
        # Legacy scoreboard keys so `aihf research scoreboard` ranks verify runs.
        payload.update(
            {
                "fund": report.challenger_return,
                "champ": report.incumbent_return,
                "spy": report.spy_return,
                "sharpe": report.challenger_sharpe,
                "max_dd": report.challenger_max_dd,
                "wf": f"{report.challenger_wf_beat}/{report.challenger_wf_years}",
                "oos": report.challenger_oos_beat_rate,
                "flip": report.promote,
                "start": start,
                "end": end,
            }
        )
        path.write_text(json.dumps(payload, indent=2))
        return report

    return build_verify_report(
        challenger_return=r_c.metrics.total_return_pct,
        incumbent_return=r_m.metrics.total_return_pct,
        spy_return=r_c.metrics.benchmark_return_pct,
        challenger_sharpe=r_c.metrics.sharpe_ratio,
        challenger_max_dd=r_c.metrics.max_drawdown_pct,
        challenger_wf=wf_c,
        incumbent_wf=wf_m,
        challenger_oos_beat_rate=g_c.champion_oos_beat_rate,
        incumbent_oos_beat_rate=g_m.champion_oos_beat_rate,
        challenger_path=str(chal),
        incumbent_path=str(champ),
        artifact=artifact_path,
    )
