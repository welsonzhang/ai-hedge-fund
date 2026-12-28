"""Calendar-year walk-forward helpers for RSI champion gates."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class YearResult:
    year: int
    fund_return: float
    benchmark_return: float

    @property
    def beat_benchmark(self) -> bool:
        return self.fund_return > self.benchmark_return

    @property
    def excess(self) -> float:
        return self.fund_return - self.benchmark_return


@dataclass(frozen=True)
class WalkForwardReport:
    years: tuple[YearResult, ...]

    @property
    def n_years(self) -> int:
        return len(self.years)

    @property
    def n_beat(self) -> int:
        return sum(1 for y in self.years if y.beat_benchmark)

    @property
    def beat_rate(self) -> float:
        return self.n_beat / self.n_years if self.years else 0.0


def calendar_years(start_year: int, end_year: int) -> list[tuple[int, str, str]]:
    """Inclusive calendar years → (year, start_iso, end_iso)."""
    if end_year < start_year:
        raise ValueError("end_year must be >= start_year")
    return [(y, f"{y}-01-01", f"{y}-12-31") for y in range(start_year, end_year + 1)]


def walk_forward_calendar(
    run_year: Callable[[str, str], tuple[float, float]],
    *,
    start_year: int = 2021,
    end_year: int = 2025,
) -> WalkForwardReport:
    """Run *run_year(start, end) → (fund_return, bench_return)* per calendar year."""
    rows: list[YearResult] = []
    for year, start, end in calendar_years(start_year, end_year):
        fund, bench = run_year(start, end)
        rows.append(YearResult(year=year, fund_return=fund, benchmark_return=bench))
    return WalkForwardReport(years=tuple(rows))


def should_flip_champion(
    *,
    challenger_wf: WalkForwardReport,
    incumbent_wf: WalkForwardReport,
    challenger_oos_beat_rate: float,
    incumbent_oos_beat_rate: float,
    challenger_total_return: float | None = None,
    incumbent_total_return: float | None = None,
) -> bool:
    """Promote challenger only if it does not regress WF, OOS, or full-sample return.

    When *challenger_total_return* / *incumbent_total_return* are both provided,
    a trailing full-sample return blocks the flip (risk overlays that improve
    Sharpe but lose total return stay trials). Omitting them preserves the
    older WF+OOS-only gate for callers that have not yet wired returns.
    """
    if challenger_oos_beat_rate < incumbent_oos_beat_rate:
        return False
    if challenger_wf.n_beat < incumbent_wf.n_beat:
        return False
    if (
        challenger_total_return is not None
        and incumbent_total_return is not None
        and challenger_total_return < incumbent_total_return
    ):
        return False
    return True
