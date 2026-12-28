"""OpenD financial-statement parser — PIT lag and field mapping."""

from hedge_fund.data.futu_financials import available_on, reports_as_financial_metrics

# Shape matches OpenD get_financials_statements for US.AAPL (item_list, not indicators).
FIXTURE = {
    "structure_list": [
        {"field_id": 8001, "display_name": "总收入"},
        {"field_id": 8004, "display_name": "毛利"},
        {"field_id": 8037, "display_name": "净利润"},
    ],
    "report_list": [
        {
            "date_time_str": "2024-09-28",
            "fiscal_year": 2024,
            "financial_type": "ANNUAL",
            "period_text": "2024/FY",
            "currency_code": "USD",
            "item_list": [
                {"field_id": 8001, "display_name": "总收入", "data": 100.0, "yoy": 10.0},
                {"field_id": 8004, "display_name": "毛利", "data": 40.0, "yoy": 5.0},
                {"field_id": 8037, "display_name": "净利润", "data": 20.0, "yoy": 8.0},
            ],
        }
    ],
}


def test_lag_uses_period_end_plus_60_when_no_filing_datetime():
    assert available_on(FIXTURE["report_list"][0], lag_days=60) == "2024-11-27"


def test_as_of_before_lag_excludes_report():
    rows = reports_as_financial_metrics("AAPL", FIXTURE, as_of="2024-11-01", period="annual", limit=10)
    assert rows == []


def test_as_of_after_lag_includes_report():
    rows = reports_as_financial_metrics("AAPL", FIXTURE, as_of="2024-11-27", period="annual", limit=10)
    assert len(rows) == 1
    assert rows[0].ticker == "AAPL"
    assert rows[0].currency == "USD"


def test_maps_revenue_and_net_income_into_margin_fields():
    rows = reports_as_financial_metrics("AAPL", FIXTURE, as_of="2024-11-27", period="annual", limit=10)
    assert rows[0].report_period == "2024-09-28"
    assert rows[0].period == "annual"
    assert rows[0].gross_margin == 0.4
    assert rows[0].net_margin == 0.2
    assert rows[0].revenue_growth == 0.10
    assert rows[0].return_on_equity is None


def test_quarterly_period_skips_annual():
    rows = reports_as_financial_metrics("AAPL", FIXTURE, as_of="2024-11-27", period="quarterly", limit=10)
    assert rows == []


def test_ttm_prefers_annual_then_latest_quarter():
    payload = {
        "structure_list": FIXTURE["structure_list"],
        "report_list": [
            {
                "date_time_str": "2024-12-31",
                "fiscal_year": 2024,
                "financial_type": "Q4",
                "period_text": "2024/Q4",
                "currency_code": "USD",
                "item_list": [{"field_id": 8001, "display_name": "总收入", "data": 30.0}],
            },
            {
                "date_time_str": "2024-09-28",
                "fiscal_year": 2024,
                "financial_type": "ANNUAL",
                "period_text": "2024/FY",
                "currency_code": "USD",
                "item_list": [{"field_id": 8001, "display_name": "总收入", "data": 100.0}],
            },
        ],
    }
    rows = reports_as_financial_metrics("AAPL", payload, as_of="2025-03-01", period="ttm", limit=10)
    assert len(rows) == 1
    assert rows[0].report_period == "2024-09-28"


def test_sorts_newest_first_and_applies_limit():
    payload = {
        "structure_list": FIXTURE["structure_list"],
        "report_list": [
            {
                "date_time_str": "2023-09-30",
                "fiscal_year": 2023,
                "financial_type": "ANNUAL",
                "period_text": "2023/FY",
                "currency_code": "USD",
                "item_list": [],
            },
            {
                "date_time_str": "2024-09-28",
                "fiscal_year": 2024,
                "financial_type": "ANNUAL",
                "period_text": "2024/FY",
                "currency_code": "USD",
                "item_list": [],
            },
        ],
    }
    rows = reports_as_financial_metrics("AAPL", payload, as_of="2025-01-01", period="annual", limit=1)
    assert [r.report_period for r in rows] == ["2024-09-28"]
