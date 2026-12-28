"""NYSE holiday helpers for paper schedule messaging."""

from datetime import date

from hedge_fund.data.us_calendar import (
    fomc_decision_days,
    is_fomc_decision_day,
    is_nyse_early_close,
    is_nyse_holiday,
    is_nyse_trading_day,
    next_fomc_decision_day,
    next_nyse_trading_day,
    nyse_early_closes,
    nyse_holidays,
)


def test_known_2024_holidays():
    hol = nyse_holidays(2024)
    assert date(2024, 1, 1) in hol  # New Year's (Mon)
    assert date(2024, 1, 15) in hol  # MLK
    assert date(2024, 2, 19) in hol  # Presidents
    assert date(2024, 3, 29) in hol  # Good Friday
    assert date(2024, 5, 27) in hol  # Memorial
    assert date(2024, 6, 19) in hol  # Juneteenth
    assert date(2024, 7, 4) in hol  # Independence
    assert date(2024, 9, 2) in hol  # Labor
    assert date(2024, 11, 28) in hol  # Thanksgiving
    assert date(2024, 12, 25) in hol  # Christmas


def test_july4_observed_friday_when_saturday():
    # 2020-07-04 was Saturday → observed Friday 2020-07-03
    assert is_nyse_holiday(date(2020, 7, 3))
    assert not is_nyse_trading_day(date(2020, 7, 3))


def test_next_trading_day_skips_weekend_and_holiday():
    # Friday Jul 3 2020 was holiday; next session Mon Jul 6
    assert next_nyse_trading_day(date(2020, 7, 2)) == date(2020, 7, 6)
    # Ordinary Friday → Monday
    assert next_nyse_trading_day(date(2024, 6, 7)) == date(2024, 6, 10)


def test_weekday_non_holiday_is_trading():
    assert is_nyse_trading_day(date(2024, 6, 5))
    assert not is_nyse_trading_day(date(2024, 6, 8))  # Saturday


def test_2024_early_closes():
    early = nyse_early_closes(2024)
    assert date(2024, 7, 3) in early  # day before Jul 4
    assert date(2024, 11, 29) in early  # day after Thanksgiving
    assert date(2024, 12, 24) in early  # Christmas Eve
    assert is_nyse_early_close(date(2024, 11, 29))
    assert not is_nyse_early_close(date(2024, 11, 28))  # full holiday


def test_fomc_decision_days_2024():
    days = fomc_decision_days(2024)
    assert date(2024, 9, 18) in days
    assert date(2024, 12, 18) in days
    assert is_fomc_decision_day(date(2024, 9, 18))
    assert not is_fomc_decision_day(date(2024, 9, 17))
    assert next_fomc_decision_day(date(2024, 9, 1)) == date(2024, 9, 18)
