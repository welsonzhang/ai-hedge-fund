"""Futu OpenAPI data client — prices and annual financials via OpenD.

Cursor's official remote MCP (`https://mcp.futunn.com/mcp`) is for the AI
client (OAuth tool calls). The backtest / paper loop needs a Python
``DataClient``. This module talks to the same Futu quote plane via OpenD
(`futu-api` on ``127.0.0.1:11111`` by default).

Coverage today: ``get_prices``, ``get_snapshot``, and
``get_financial_metrics`` (OpenD statements, 60d lag when no filing stamp).
News, earnings, insider trades, and the PIT screener still return empty /
None (not silent infra failures). PEAD and LLM analysts will abstain until
another source fills those gaps; quality hold uses statement metrics.
"""

from __future__ import annotations

import logging
import os
import time
from datetime import date, datetime, timedelta

from hedge_fund.data.models import (
    CompanyFacts,
    CompanyNews,
    Earnings,
    EarningsRecord,
    FinancialMetrics,
    InsiderTrade,
    Price,
    PriceSnapshot,
)
from hedge_fund.data.screener import OrderBy, SCREEN_LIMIT, ScreenerFields, ScreenFilter, ScreenRow

logger = logging.getLogger(__name__)

PROVIDER_ENV = "HEDGE_FUND_DATA_PROVIDER"
FUTU_HOST_ENV = "FUTU_OPEND_HOST"
FUTU_PORT_ENV = "FUTU_OPEND_PORT"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 11111
# Pad the first OpenD pull so momentum lookback does not trigger a second fetch.
HISTORY_PAD_DAYS = 180
# OpenD allows ~60 history-kline calls / 30s; keep headroom between pulls.
MIN_HISTORY_GAP_SEC = 0.6
# OpenD allows ~30 financials-statement calls / 30s.
MIN_FINANCIALS_GAP_SEC = 1.1
# Default OpenD page is 10 mixed reports (~2y). Annual num=50 covers decades.
FINANCIALS_PAGE_SIZE = 50

# Markets we accept as an already-qualified Futu code prefix.
_KNOWN_PREFIXES = frozenset({
    "US", "HK", "SH", "SZ", "BJ", "SG", "JP", "KR", "AU", "CA", "BMS", "FX", "GI", "CC",
})


def _financials_page_done(next_key) -> bool:
    return next_key in (None, -1, "-1", 0, "0")


class FutuClientError(Exception):
    """OpenD / quote call failed for infrastructure reasons."""

    def __init__(self, message: str, *, path: str | None = None) -> None:
        super().__init__(message)
        self.path = path


def to_futu_code(ticker: str) -> str:
    """Map engine tickers (``AAPL``, ``SPY``) to Futu codes (``US.AAPL``)."""
    text = ticker.strip().upper()
    if not text:
        raise ValueError("empty ticker")
    if "." in text:
        prefix, _, rest = text.partition(".")
        if prefix in _KNOWN_PREFIXES and rest:
            return f"{prefix}.{rest}"
    return f"US.{text}"


def from_futu_code(code: str) -> str:
    """Strip a leading ``US.`` so engine books keep bare US tickers."""
    text = code.strip().upper()
    if text.startswith("US."):
        return text[3:]
    return text


def futu_provider_selected() -> bool:
    return os.environ.get(PROVIDER_ENV, "futu").strip().lower() in {"futu", "futu-mcp", "opend"}


def has_futu_opend() -> bool:
    """True when OpenD's TCP port is accepting connections (fast probe)."""
    import socket

    host = os.environ.get(FUTU_HOST_ENV, DEFAULT_HOST)
    port = int(os.environ.get(FUTU_PORT_ENV, DEFAULT_PORT))
    try:
        with socket.create_connection((host, port), timeout=0.4):
            return True
    except OSError:
        return False


class FutuClient:
    """``DataClient`` backed by Futu OpenD historical K-lines + snapshots."""

    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        meter=None,
    ) -> None:
        self._host = host or os.environ.get(FUTU_HOST_ENV, DEFAULT_HOST)
        self._port = port if port is not None else int(os.environ.get(FUTU_PORT_ENV, DEFAULT_PORT))
        self.meter = meter
        self._ctx = None
        # One OpenD history pull per code covers the whole backtest window;
        # per-session mark lookups then hit this cache (OpenD caps ~60 pulls / 30s).
        self._bars: dict[str, dict[str, Price]] = {}
        self._span: dict[str, tuple[str, str]] = {}
        self._last_history_call = 0.0
        self._last_financials_call = 0.0
        self._financials: dict[str, dict] = {}

    def __enter__(self) -> FutuClient:
        from futu import OpenQuoteContext

        self._ctx = OpenQuoteContext(host=self._host, port=self._port)
        return self

    def __exit__(self, *exc) -> None:
        if self._ctx is not None:
            self._ctx.close()
            self._ctx = None

    def _quote(self):
        if self._ctx is None:
            raise FutuClientError(
                f"FutuClient is not connected; use `with FutuClient() as fd:` "
                f"(OpenD at {self._host}:{self._port})"
            )
        return self._ctx

    # ------------------------------------------------------------------
    # Prices
    # ------------------------------------------------------------------

    def get_prices(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
        interval: str = "day",
        interval_multiplier: int = 1,
    ) -> list[Price]:
        if interval != "day" or interval_multiplier != 1:
            raise FutuClientError(
                f"FutuClient only supports daily bars (got interval={interval!r}, "
                f"multiplier={interval_multiplier})"
            )
        if start_date > end_date:
            return []

        code = to_futu_code(ticker)
        lo, hi = self._span.get(code, (None, None))
        if lo is None or start_date < lo or end_date > hi:
            # Never nibble day-by-day: one OpenD pull covers pad(start)..today.
            # A short first request used to set a tiny span, then each session
            # extended `hi` by one day and burned the history-kline quota.
            from hedge_fund.data.sessions import completed_through

            anchor_start = min(start_date, lo or start_date)
            fetch_start = (date.fromisoformat(anchor_start) - timedelta(days=HISTORY_PAD_DAYS)).isoformat()
            if lo is not None:
                fetch_start = min(fetch_start, lo)
            fetch_end = max(end_date, hi or end_date, completed_through())
            self._pull_history(code, fetch_start, fetch_end)
            self._span[code] = (fetch_start, fetch_end)

        by_day = self._bars.get(code, {})
        return [by_day[day] for day in sorted(by_day) if start_date <= day <= end_date]

    def _throttle_history(self) -> None:
        wait = MIN_HISTORY_GAP_SEC - (time.monotonic() - self._last_history_call)
        if wait > 0:
            time.sleep(wait)

    def _pull_history(self, code: str, start_date: str, end_date: str) -> None:
        from futu import AuType, KLType, RET_OK

        if start_date > end_date:
            return
        ctx = self._quote()
        page_req_key = None
        bucket = self._bars.setdefault(code, {})
        while True:
            ret, data, page_req_key = self._history_kline(
                ctx, code, start_date, end_date, page_req_key, AuType, KLType, RET_OK,
            )
            if self.meter is not None:
                self.meter.record(f"futu://history-kline/{code}")
            if data is None or getattr(data, "empty", True):
                break
            for _, row in data.iterrows():
                time_key = row.get("time_key") or row.get("time")
                day = str(time_key)[:10]
                if day < start_date or day > end_date:
                    continue
                bucket[day] = Price(
                    open=float(row["open"]),
                    close=float(row["close"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    volume=int(row.get("volume") or 0),
                    time=day,
                )
            if page_req_key is None:
                break

    def _history_kline(self, ctx, code, start_date, end_date, page_req_key, AuType, KLType, RET_OK):
        last_msg = ""
        for attempt in range(8):
            self._throttle_history()
            ret, data, next_key = ctx.request_history_kline(
                code,
                start=start_date,
                end=end_date,
                ktype=KLType.K_DAY,
                autype=AuType.QFQ,
                max_count=1000,
                page_req_key=page_req_key,
            )
            self._last_history_call = time.monotonic()
            if ret == RET_OK:
                return ret, data, next_key
            last_msg = str(data)
            if "频率" in last_msg or "frequen" in last_msg.lower():
                logger.warning("OpenD history rate limit on %s; sleeping 32s (attempt %d)", code, attempt + 1)
                time.sleep(32)
                continue
            raise FutuClientError(f"request_history_kline({code}): {data}", path=code)
        raise FutuClientError(f"request_history_kline({code}): {last_msg}", path=code)

    def get_snapshot(self, ticker: str) -> PriceSnapshot | None:
        from futu import RET_OK

        code = to_futu_code(ticker)
        ctx = self._quote()
        ret, data = ctx.get_market_snapshot([code])
        if self.meter is not None:
            self.meter.record(f"futu://snapshot/{code}")
        if ret != RET_OK:
            raise FutuClientError(f"get_market_snapshot({code}): {data}", path=code)
        if data is None or getattr(data, "empty", True):
            return None
        row = data.iloc[0]
        price = float(row.get("last_price") or row.get("price") or 0)
        if price <= 0:
            return None
        change = row.get("change_val")
        change_pct = row.get("change_rate")
        return PriceSnapshot(
            ticker=from_futu_code(code),
            price=price,
            time=datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            day_change=float(change) if change is not None else None,
            day_change_percent=float(change_pct) if change_pct is not None else None,
        )

    def _throttle_financials(self) -> None:
        wait = MIN_FINANCIALS_GAP_SEC - (time.monotonic() - self._last_financials_call)
        if wait > 0:
            time.sleep(wait)

    def get_financial_metrics(self, ticker, end_date, period="ttm", limit=10) -> list[FinancialMetrics]:
        from futu import RET_OK

        from hedge_fund.data.futu_financials import reports_as_financial_metrics

        code = to_futu_code(ticker)
        engine_ticker = from_futu_code(code)
        if engine_ticker not in self._financials:
            self._financials[engine_ticker] = self._fetch_financials_statements(code, RET_OK)
        payload = self._financials[engine_ticker]
        return reports_as_financial_metrics(
            engine_ticker,
            payload,
            as_of=end_date,
            period=period,
            limit=limit,
        )

    def _fetch_financials_statements(self, code: str, RET_OK) -> dict:
        """Pull annual statements with paging; default OpenD page is too short for 5y PIT."""
        ctx = self._quote()
        merged: dict = {"structure_list": [], "report_list": []}
        next_key = None
        for _page in range(8):
            data = self._financials_page(ctx, code, RET_OK, next_key)
            if not isinstance(data, dict):
                break
            if not merged["structure_list"]:
                merged["structure_list"] = data.get("structure_list") or []
            merged["report_list"].extend(data.get("report_list") or [])
            next_key = data.get("next_key")
            if _financials_page_done(next_key):
                break
        return merged

    def _financials_page(self, ctx, code: str, RET_OK, next_key) -> dict:
        last_msg = ""
        kwargs: dict = {"financial_type": "ANNUAL", "num": FINANCIALS_PAGE_SIZE}
        if not _financials_page_done(next_key) and next_key is not None:
            kwargs["next_key"] = next_key
        for attempt in range(8):
            self._throttle_financials()
            ret, data = ctx.get_financials_statements(code, **kwargs)
            self._last_financials_call = time.monotonic()
            if self.meter is not None:
                self.meter.record(f"futu://financials/{code}")
            if ret == RET_OK:
                return data if isinstance(data, dict) else {}
            last_msg = str(data)
            if "频率" in last_msg or "frequen" in last_msg.lower():
                logger.warning(
                    "OpenD financials rate limit on %s; sleeping 32s (attempt %d)",
                    code, attempt + 1,
                )
                time.sleep(32)
                continue
            raise FutuClientError(f"get_financials_statements({code}): {data}", path=code)
        raise FutuClientError(f"get_financials_statements({code}): {last_msg}", path=code)

    # ------------------------------------------------------------------
    # Unsupported on Futu quote plane — empty, not raised
    # ------------------------------------------------------------------

    def get_news(self, ticker, end_date, start_date=None, limit=1000) -> list[CompanyNews]:
        return []

    def get_insider_trades(self, ticker, end_date, start_date=None, limit=1000) -> list[InsiderTrade]:
        return []

    def get_company_facts(self, ticker: str) -> CompanyFacts | None:
        return None

    def get_earnings(self, ticker: str) -> Earnings | None:
        return None

    def get_earnings_history(self, ticker: str, limit: int = 12) -> list[EarningsRecord]:
        return []

    def get_market_cap(self, ticker: str, end_date: str) -> float | None:
        return None

    def screen(
        self,
        as_of: str,
        filters: list[ScreenFilter],
        *,
        order_by: OrderBy | None = None,
        limit: int = SCREEN_LIMIT,
    ) -> list[ScreenRow]:
        return []

    def screener_fields(self) -> ScreenerFields:
        return ScreenerFields(
            numeric=frozenset(),
            sectors=frozenset(),
            industries=frozenset(),
            operators=frozenset(),
        )
