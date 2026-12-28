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


def is_nyse_trading_day(day: date) -> bool:
    return day.weekday() < 5 and not is_nyse_holiday(day)


def next_nyse_trading_day(after: date) -> date:
    """First regular NYSE session strictly after *after*."""
    day = after + timedelta(days=1)
    while not is_nyse_trading_day(day):
        day += timedelta(days=1)
    return day
