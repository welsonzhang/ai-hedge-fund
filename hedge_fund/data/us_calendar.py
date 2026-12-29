"""Minimal NYSE holiday calendar for paper-scheduler messaging.

Backtests already discover sessions from benchmark bars; this module only
helps humans/cron know the *next expected* regular close when the fund is
idle (weekends + common US exchange holidays). Not a substitute for
observing the benchmark print.
"""

from __future__ import annotations

from datetime import date, timedelta


def _easter_sunday(year: int) -> date:
    """Anonymous Gregorian algorithm → Western Easter Sunday."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def _observed(d: date) -> date:
    """Shift Sat→Fri, Sun→Mon for fixed-date holidays."""
    if d.weekday() == 5:
        return d - timedelta(days=1)
    if d.weekday() == 6:
        return d + timedelta(days=1)
    return d


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """n-th weekday (0=Mon) in month; n=-1 → last."""
    if n > 0:
        d = date(year, month, 1)
        d += timedelta(days=(weekday - d.weekday()) % 7)
        return d + timedelta(weeks=n - 1)
    # last
    if month == 12:
        d = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        d = date(year, month + 1, 1) - timedelta(days=1)
    d -= timedelta(days=(d.weekday() - weekday) % 7)
    return d


def nyse_holidays(year: int) -> frozenset[date]:
    """Full-day NYSE closures for *year* (observed rules; no early closes)."""
    days = {
        _observed(date(year, 1, 1)),  # New Year's
        _nth_weekday(year, 1, 0, 3),  # MLK
        _nth_weekday(year, 2, 0, 3),  # Presidents
        _easter_sunday(year) - timedelta(days=2),  # Good Friday
        _nth_weekday(year, 5, 0, -1),  # Memorial
        _observed(date(year, 6, 19)),  # Juneteenth
        _observed(date(year, 7, 4)),  # Independence
        _nth_weekday(year, 9, 0, 1),  # Labor
        _nth_weekday(year, 11, 3, 4),  # Thanksgiving
        _observed(date(year, 12, 25)),  # Christmas
    }
    # New Year's of next year can observe into December of this year.
    observed_ny = _observed(date(year + 1, 1, 1))
    if observed_ny.year == year:
        days.add(observed_ny)
    return frozenset(days)


def is_nyse_holiday(day: date) -> bool:
    return day in nyse_holidays(day.year)


def nyse_early_closes(year: int) -> frozenset[date]:
    """Full-session half-days (1:00 PM ET close) commonly observed by NYSE.

    Approximate fixed rules used for scheduler messaging — not a substitute
    for exchange notices. Includes day-before Independence Day when Jul 4
    is a weekday, day after Thanksgiving, and Christmas Eve when a weekday.
    """
    days: set[date] = set()
    july4 = date(year, 7, 4)
    if july4.weekday() < 5:
        days.add(july4 - timedelta(days=1))
    elif july4.weekday() == 5:  # Sat → Fri is holiday observed; Thu early
        days.add(july4 - timedelta(days=2))
    # Sunday Jul 4 → Mon observed holiday; no separate early-close rule here.
    thanksgiving = _nth_weekday(year, 11, 3, 4)
    days.add(thanksgiving + timedelta(days=1))  # Friday after
    xmas_eve = date(year, 12, 24)
    if xmas_eve.weekday() < 5:
        days.add(xmas_eve)
    # Drop any day that is a full holiday.
    return frozenset(d for d in days if d not in nyse_holidays(year) and d.weekday() < 5)


def is_nyse_early_close(day: date) -> bool:
    return day in nyse_early_closes(day.year)


# FOMC rate-decision / statement days (2pm ET announcements). Static table for
# scheduler messaging only — not used to skip paper ticks or invent closes.
# Sourced from published Fed calendars; extend yearly as needed.
_FOMC_DECISION_DAYS: frozenset[date] = frozenset(
    date.fromisoformat(s)
    for s in (
        # 2021
        "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16",
        "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
        # 2022
        "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15",
        "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
        # 2023
        "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14",
        "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
        # 2024
        "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12",
        "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
        # 2025
        "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
        "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
        # 2026 (published schedule)
        "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17",
        "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09",
    )
)


def fomc_decision_days(year: int | None = None) -> frozenset[date]:
    """FOMC statement days; optionally filter to *year*."""
    if year is None:
        return _FOMC_DECISION_DAYS
    return frozenset(d for d in _FOMC_DECISION_DAYS if d.year == year)


def is_fomc_decision_day(day: date) -> bool:
    return day in _FOMC_DECISION_DAYS


def next_fomc_decision_day(after: date) -> date | None:
    """Next FOMC decision day strictly after *after*, or None if unknown."""
    later = sorted(d for d in _FOMC_DECISION_DAYS if d > after)
    return later[0] if later else None


def is_nyse_trading_day(day: date) -> bool:
    return day.weekday() < 5 and not is_nyse_holiday(day)


def next_nyse_trading_day(after: date) -> date:
    """First regular NYSE session strictly after *after*."""
    day = after + timedelta(days=1)
    while not is_nyse_trading_day(day):
        day += timedelta(days=1)
    return day
