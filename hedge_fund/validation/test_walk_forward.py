"""Calendar walk-forward gate helpers."""

import pytest

from hedge_fund.validation.walk_forward import (
    WalkForwardReport,
    YearResult,
    calendar_years,
    should_flip_champion,
    walk_forward_calendar,
    year_windows,
)


def test_calendar_years_inclusive():
    assert calendar_years(2021, 2023) == [
        (2021, "2021-01-01", "2021-12-31"),
        (2022, "2022-01-01", "2022-12-31"),
        (2023, "2023-01-01", "2023-12-31"),
    ]


def test_walk_forward_calendar_counts_beats():
    returns = {
        "2021-01-01": (0.40, 0.30),
        "2022-01-01": (-0.20, -0.18),
        "2023-01-01": (0.50, 0.25),
    }

    def run(start: str, end: str) -> tuple[float, float]:
        return returns[start]

    report = walk_forward_calendar(run, start_year=2021, end_year=2023)
    assert report.n_years == 3
    assert report.n_beat == 2
    assert report.beat_rate == 2 / 3
    assert report.years[1].excess == pytest.approx(-0.02)


def test_should_flip_requires_no_wf_regression():
    challenger = WalkForwardReport(
        years=(
            YearResult(2021, 0.4, 0.3),
            YearResult(2022, -0.20, -0.18),  # miss
            YearResult(2023, 0.5, 0.3),
        )
    )
    incumbent = WalkForwardReport(
        years=(
            YearResult(2021, 0.4, 0.3),
            YearResult(2022, -0.18, -0.18),  # tie-ish beat via >
            YearResult(2023, 0.5, 0.3),
        )
    )
    # Fix incumbent 2022 to clearly beat
    incumbent = WalkForwardReport(
        years=(
            YearResult(2021, 0.4, 0.3),
            YearResult(2022, -0.17, -0.18),
            YearResult(2023, 0.5, 0.3),
        )
    )
    assert challenger.n_beat == 2
    assert incumbent.n_beat == 3
    assert should_flip_champion(
        challenger_wf=challenger,
        incumbent_wf=incumbent,
        challenger_oos_beat_rate=1.0,
        incumbent_oos_beat_rate=1.0,
    ) is False
    # Equal WF + equal OOS → allowed (caller may still require excess edge)
    equal = WalkForwardReport(years=incumbent.years)
    assert should_flip_champion(
        challenger_wf=equal,
        incumbent_wf=incumbent,
        challenger_oos_beat_rate=1.0,
        incumbent_oos_beat_rate=1.0,
    ) is True


def test_should_flip_blocks_trailing_full_sample_return():
    equal = WalkForwardReport(
        years=(
            YearResult(2021, 0.4, 0.3),
            YearResult(2022, -0.17, -0.18),
            YearResult(2023, 0.5, 0.3),
        )
    )
    assert should_flip_champion(
        challenger_wf=equal,
        incumbent_wf=equal,
        challenger_oos_beat_rate=1.0,
        incumbent_oos_beat_rate=1.0,
        challenger_total_return=2.049,
        incumbent_total_return=2.086,
    ) is False
    assert should_flip_champion(
        challenger_wf=equal,
        incumbent_wf=equal,
        challenger_oos_beat_rate=1.0,
        incumbent_oos_beat_rate=1.0,
        challenger_total_return=2.086,
        incumbent_total_return=2.074,
    ) is True


def test_year_windows_clips_partial_final_year():
    rows = year_windows("2021-01-01", "2026-12-28")
    assert rows[0] == (2021, "2021-01-01", "2021-12-31", False)
    assert rows[-1] == (2026, "2026-01-01", "2026-12-28", True)
    assert len(rows) == 6


def test_year_windows_full_years_not_partial():
    rows = year_windows("2021-01-01", "2025-12-31")
    assert all(not p for *_, p in rows)
    assert len(rows) == 5


def test_walk_forward_calendar_iso_partial_marks_year_result():
    def run(start: str, end: str) -> tuple[float, float]:
        return (0.1, 0.05)

    report = walk_forward_calendar(run, start="2025-01-01", end="2026-06-30")
    assert report.n_years == 2
    assert report.years[0].partial is False
    assert report.years[1].partial is True
    assert report.years[1].year == 2026
