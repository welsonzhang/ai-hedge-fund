"""Parse Futu OpenD ``get_financials_statements`` payloads into PIT metrics.

OpenD reports do not include a filing datetime. When it is missing, metrics
become usable ``lag_days`` (default 60) after the period-end ``date_time_str``.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from hedge_fund.data.models import FinancialMetrics

_ANNUAL = "ANNUAL"
_QUARTER_TYPES = frozenset({"Q1", "Q2", "Q3", "Q4", "QUARTERLY", "QUARTER"})

# Default OpenD income-statement field ids (US.AAPL structure_list, Dec 2026).
_FIELD_REVENUE = "总收入"
_FIELD_GROSS = "毛利"
_FIELD_NET_INCOME = "净利润"
_FIELD_EPS = "基本每股收益"
_FIELD_EPS_DILUTED = "稀释每股收益"

_DEFAULT_IDS = {
    _FIELD_REVENUE: 8001,
    _FIELD_GROSS: 8004,
    _FIELD_NET_INCOME: 8037,
    _FIELD_EPS: 8047,
    _FIELD_EPS_DILUTED: 8048,
}


def available_on(report: dict, *, lag_days: int = 60) -> str:
    """YYYY-MM-DD when this report may be used without lookahead."""
    for key in ("filing_datetime", "filing_date", "publish_time"):
        raw = report.get(key)
        if raw:
            return _as_ymd(raw)
    period_end = _as_ymd(report.get("date_time_str") or report.get("date_time"))
    return (_parse_ymd(period_end) + timedelta(days=lag_days)).isoformat()


def reports_as_financial_metrics(
    ticker: str,
    payload: dict,
    *,
    as_of: str,
    period: str,
    limit: int,
) -> list[FinancialMetrics]:
    """Filter OpenD ``report_list`` to PIT-eligible ``FinancialMetrics`` rows."""
    as_of_day = _parse_ymd(_as_ymd(as_of))
    structure = payload.get("structure_list") or []
    field_ids = _field_ids_from_structure(structure)

    eligible: list[dict] = []
    for report in payload.get("report_list") or []:
        if not _matches_period(report.get("financial_type"), period):
            continue
        try:
            ready = _parse_ymd(available_on(report))
        except (TypeError, ValueError):
            continue
        if ready <= as_of_day:
            eligible.append(report)

    if period.lower() == "ttm":
        annual = [r for r in eligible if _norm_type(r.get("financial_type")) == _ANNUAL]
        eligible = annual or eligible

    eligible.sort(key=_report_sort_key, reverse=True)
    if limit >= 0:
        eligible = eligible[:limit]

    period_label = period.lower()
    rows: list[FinancialMetrics] = []
    for report in eligible:
        rows.append(_to_metrics(ticker, report, period_label, field_ids))
    return rows


def _matches_period(financial_type: object, period: str) -> bool:
    kind = _norm_type(financial_type)
    want = period.lower()
    if want == "annual":
        return kind == _ANNUAL
    if want == "quarterly":
        return kind in _QUARTER_TYPES or (kind.startswith("Q") and kind != _ANNUAL)
    if want == "ttm":
        return True
    return kind == want.upper()


def _norm_type(financial_type: object) -> str:
    return str(financial_type or "").strip().upper()


def _report_sort_key(report: dict) -> tuple[str, int]:
    try:
        stamp = _as_ymd(report.get("date_time_str") or report.get("date_time"))
    except (TypeError, ValueError):
        stamp = ""
    year = int(report.get("fiscal_year") or 0)
    return (stamp, year)


def _field_ids_from_structure(structure: list) -> dict[str, int]:
    ids = dict(_DEFAULT_IDS)
    for item in structure:
        name = item.get("display_name")
        fid = item.get("field_id")
        if name and fid is not None:
            ids[str(name)] = int(fid)
    return ids


def _item_values(report: dict) -> dict[int, dict]:
    values: dict[int, dict] = {}
    items = report.get("item_list")
    if items:
        for item in items:
            fid = item.get("field_id")
            if fid is not None:
                values[int(fid)] = item
        return values
    indicators = report.get("indicators") or {}
    for key, val in indicators.items():
        try:
            fid = int(key)
        except (TypeError, ValueError):
            continue
        if isinstance(val, dict):
            values[fid] = val
        else:
            values[fid] = {"data": val}
    return values


def _lookup(values: dict[int, dict], field_ids: dict[str, int], name: str) -> dict | None:
    fid = field_ids.get(name)
    if fid is None:
        return None
    return values.get(int(fid))


def _num(item: dict | None, key: str = "data") -> float | None:
    if not item:
        return None
    raw = item.get(key)
    if raw is None:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def _ratio(num: float | None, den: float | None) -> float | None:
    if num is None or den is None or den == 0:
        return None
    return num / den


def _to_metrics(
    ticker: str,
    report: dict,
    period: str,
    field_ids: dict[str, int],
) -> FinancialMetrics:
    values = _item_values(report)
    revenue = _num(_lookup(values, field_ids, _FIELD_REVENUE))
    gross = _num(_lookup(values, field_ids, _FIELD_GROSS))
    net_income = _num(_lookup(values, field_ids, _FIELD_NET_INCOME))
    eps = _num(_lookup(values, field_ids, _FIELD_EPS))
    if eps is None:
        eps = _num(_lookup(values, field_ids, _FIELD_EPS_DILUTED))
    yoy = _num(_lookup(values, field_ids, _FIELD_REVENUE), "yoy")
    revenue_growth = None if yoy is None else yoy / 100.0
    ready = available_on(report)
    report_period = _as_ymd(report.get("date_time_str") or report.get("date_time"))
    return FinancialMetrics(
        ticker=ticker,
        report_period=report_period,
        period=period,
        currency=report.get("currency_code"),
        filing_date=ready,
        gross_margin=_ratio(gross, revenue),
        net_margin=_ratio(net_income, revenue),
        earnings_per_share=eps,
        revenue_growth=revenue_growth,
    )


def _as_ymd(raw: object) -> str:
    if isinstance(raw, datetime):
        return raw.date().isoformat()
    if isinstance(raw, date):
        return raw.isoformat()
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        # OpenD ``date_time`` is a unix timestamp (seconds).
        ts = int(raw)
        if ts > 10**12:
            ts //= 1000
        return datetime.fromtimestamp(ts, tz=timezone.utc).date().isoformat()
    text = str(raw).strip()
    if not text:
        raise ValueError("empty date")
    if text[:10].count("-") == 2:
        return text[:10]
    parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return parsed.date().isoformat()


def _parse_ymd(text: str) -> date:
    return date.fromisoformat(text[:10])
