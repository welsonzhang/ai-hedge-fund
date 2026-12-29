# Quality Long-Hold Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship an OpenD-backed quality screener, quarterly equal-weight long-hold model, and Cursor SDK veto/replace adapter so we can backtest/paper a Buffett-style hold book against momentum and buy-hold baselines.

**Architecture:** Extend `FutuClient` to map OpenD statements into PIT-lagged `FinancialMetrics`. A pure `QualityScreener` ranks an investable list into Top N. `QualityHoldModel` emits equal long-only convictions for the accepted set. On rebalance, optional `CursorVetoAdapter` may veto/replace among rule-passers only; LLM failure falls back to rules-only. Mandate template uses new `quarterly` cadence.

**Tech Stack:** Python 3.12, existing `hedge_fund` pipeline, Futu OpenD (`futu-api`), optional `cursor-sdk` + `CURSOR_API_KEY`, pytest, uv/venv.

**Spec:** `docs/superpowers/specs/2026-12-29-quality-longhold-design.md`

## Global Constraints

- Educational / research only; do not enable live trading; LLM never places orders.
- Point-in-time honesty: no snapshot-only fields in historical backtests; use statement periods + 60-day lag when publish time missing.
- Cursor calls at most **once per quarterly rebalance**; unit tests never require network or `CURSOR_API_KEY`.
- Cursor cannot admit tickers the screener rejected.
- One small focused commit per task; no force-push; no secrets in git.
- Defaults: Top N=20, PE soft cap=80 (PIT-safe only), single-name cap=25%, DD cap=35%, model `composer-2.5`.

---

## File map

| Path | Responsibility |
|------|----------------|
| `hedge_fund/fund/spec.py` | Add `quarterly` to `Cadence` |
| `hedge_fund/pipeline/` / `hedge_fund/backtesting/fund.py` | Honor `quarterly` in rebalance grid helpers |
| `hedge_fund/data/futu_financials.py` | Parse OpenD `get_financials_statements` → metrics rows + lag rule |
| `hedge_fund/data/futu_client.py` | Implement `get_financial_metrics` via parser + cache |
| `hedge_fund/data/test_futu_financials.py` | Fixture-based parser / lag tests |
| `hedge_fund/signals/quality_screener.py` | Rank investable universe → Top N + metrics blob |
| `hedge_fund/signals/test_quality_screener.py` | Screener unit tests |
| `hedge_fund/llm/cursor_veto.py` | Cursor SDK adapter + JSON schema parse + fallback |
| `hedge_fund/llm/test_cursor_veto.py` | Fake agent; no network |
| `hedge_fund/signals/quality_hold.py` | QuantModel emitting equal scores for accepted names |
| `hedge_fund/signals/__init__.py` | Register `quality_hold` |
| `hedge_fund/fund/test_spec.py` | Expect `quality_hold` approach/horizon |
| `docs/rsi/universes/us50.yaml` | Seed investable list (~50 liquid US large-caps) |
| `docs/rsi/mandates/sim-1m-quality.yaml` | Quarterly quality mandate template |
| `docs/rsi/state.md` / lessons / changelog | After verify, record comparison (final task) |

---

### Task 1: Add `quarterly` rebalance cadence

**Files:**
- Modify: `hedge_fund/fund/spec.py` (`Cadence` alias)
- Modify: `hedge_fund/backtesting/fund.py` (`rebalance_grid` / `is_rebalance_session` if defined there or nearby)
- Modify: `hedge_fund/backtesting/test_fund.py`
- Grep and update any `Literal` / validation that lists cadences only

**Interfaces:**
- Consumes: existing `rebalance_grid(days, cadence)` 
- Produces: `cadence="quarterly"` → first trading day of each calendar quarter (Jan/Apr/Jul/Oct), always including the first day in range

- [ ] **Step 1: Write the failing test**

```python
def test_grid_quarterly_first_trading_day_of_quarter():
    days = [
        "2024-01-02", "2024-01-03", "2024-02-01", "2024-03-01",
        "2024-04-01", "2024-04-02", "2024-07-01", "2024-10-01", "2024-10-02",
    ]
    assert rebalance_grid(days, "quarterly") == [
        "2024-01-02", "2024-04-01", "2024-07-01", "2024-10-01",
    ]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest hedge_fund/backtesting/test_fund.py::test_grid_quarterly_first_trading_day_of_quarter -v`  
Expected: FAIL (unknown cadence or wrong grid)

- [ ] **Step 3: Implement quarterly in cadence type + grid helper**

Update `Cadence` to include `"quarterly"`. In `is_rebalance_session` / `rebalance_grid`, treat quarterly like monthly but key on `(year, quarter)` where `quarter = (month - 1) // 3`.

- [ ] **Step 4: Run tests**

Run: `python -m pytest hedge_fund/backtesting/test_fund.py hedge_fund/fund/test_spec.py -q`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/fund/spec.py hedge_fund/backtesting/fund.py hedge_fund/backtesting/test_fund.py
git commit -m "Add quarterly rebalance cadence for quality mandates."
```

---

### Task 2: OpenD financials parser (PIT lag)

**Files:**
- Create: `hedge_fund/data/futu_financials.py`
- Create: `hedge_fund/data/test_futu_financials.py`

**Interfaces:**
- Consumes: raw OpenD dict shaped like `{ "structure_list": [...], "report_list": [...] }`
- Produces:
  - `available_on(report, *, lag_days: int = 60) -> str` → YYYY-MM-DD when metrics may be used
  - `reports_as_financial_metrics(ticker: str, payload: dict, *, as_of: str, period: str, limit: int) -> list[FinancialMetrics]`
  - Map at least: currency, report_period from `period_text` / `date_time_str`, net income / revenue from `structure_list` field ids when present into `FinancialMetrics` nullable fields (`return_on_equity` may stay None if not computable)

- [ ] **Step 1: Write failing tests with a minimal fixture**

```python
FIXTURE = {
    "structure_list": [
        {"field_id": 8001, "display_name": "总收入"},
        {"field_id": 8004, "display_name": "毛利"},
    ],
    "report_list": [
        {
            "date_time_str": "2024-09-28",
            "fiscal_year": 2024,
            "financial_type": "ANNUAL",
            "period_text": "2024/FY",
            "currency_code": "USD",
            "indicators": {"8001": 100.0, "8004": 40.0},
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
```

Adapt `indicators` key names to whatever OpenD actually nests after inspecting one live payload in a throwaway script; keep the fixture equal to production shape.

- [ ] **Step 2: Run tests — expect FAIL**

Run: `python -m pytest hedge_fund/data/test_futu_financials.py -v`

- [ ] **Step 3: Implement parser**

Implement `available_on` and `reports_as_financial_metrics`. Filter `financial_type` for annual vs quarter based on `period` argument (`annual` / `quarterly` / `ttm`→prefer annual then latest). Sort newest-first; apply `limit`.

- [ ] **Step 4: Tests PASS**

Run: `python -m pytest hedge_fund/data/test_futu_financials.py -q`

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/data/futu_financials.py hedge_fund/data/test_futu_financials.py
git commit -m "Parse OpenD financial statements with filing lag for PIT use."
```

---

### Task 3: Wire `FutuClient.get_financial_metrics`

**Files:**
- Modify: `hedge_fund/data/futu_client.py`
- Modify: `hedge_fund/data/test_futu_client.py`

**Interfaces:**
- Consumes: `reports_as_financial_metrics`, OpenD `get_financials_statements(code: str)`
- Produces: non-empty `list[FinancialMetrics]` when OpenD returns reports (integration); unit test with monkeypatched `_quote().get_financials_statements`

- [ ] **Step 1: Failing unit test with monkeypatch**

```python
def test_futu_get_financial_metrics_maps_statements(monkeypatch):
    client = FutuClient.__new__(FutuClient)
    client._ctx = object()
    client._host, client._port = "127.0.0.1", 11111
    client.meter = None
    def fake_statements(code, **kwargs):
        assert code == "US.AAPL"
        return 0, FIXTURE  # RET_OK
    client._quote = lambda: type("Q", (), {"get_financials_statements": fake_statements})()
    rows = FutuClient.get_financial_metrics(client, "AAPL", "2024-12-01", period="annual", limit=5)
    assert rows and rows[0].ticker == "AAPL"
```

- [ ] **Step 2: Run — expect FAIL** (still returns `[]`)

- [ ] **Step 3: Implement** with in-memory cache `dict[ticker, payload]` per client instance; on OpenD error **raise** `FutuClientError` (do not silent-empty on infra failure). Empty `report_list` → `[]`.

- [ ] **Step 4: Tests PASS**

Run: `python -m pytest hedge_fund/data/test_futu_client.py hedge_fund/data/test_futu_financials.py -q`

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/data/futu_client.py hedge_fund/data/test_futu_client.py
git commit -m "Implement FutuClient.get_financial_metrics from OpenD statements."
```

---

### Task 4: Quality screener

**Files:**
- Create: `hedge_fund/signals/quality_screener.py`
- Create: `hedge_fund/signals/test_quality_screener.py`

**Interfaces:**
- Consumes: `DataClient.get_financial_metrics(ticker, as_of, period="annual", limit=4)`
- Produces:

```python
@dataclass(frozen=True)
class QualityCandidate:
    ticker: str
    score: float
    metrics: dict[str, float | None]

def screen_quality(
    data: DataClient,
    universe: list[str],
    as_of: str,
    *,
    top_n: int = 20,
    pe_cap: float | None = 80.0,
) -> list[QualityCandidate]:
    ...
```

Scoring v1: prefer higher `return_on_equity` when present; else use net margin / revenue growth proxy from consecutive annual rows if fields exist; exclude non-positive earnings proxies when clearly negative. If `price_to_earnings_ratio` present and `pe_cap` set, drop when `pe > pe_cap`. Return at most `top_n`, highest score first.

- [ ] **Step 1: Failing tests with fake DataClient**

```python
class FakeFD:
    def __init__(self, rows): self._rows = rows
    def get_financial_metrics(self, ticker, end_date, period="ttm", limit=10):
        return self._rows.get(ticker, [])

def test_screen_ranks_and_limits_top_n():
    ...
def test_screen_drops_pe_above_cap_when_present():
    ...
```

- [ ] **Step 2: Run — FAIL**

- [ ] **Step 3: Implement `screen_quality`**

- [ ] **Step 4: PASS**

Run: `python -m pytest hedge_fund/signals/test_quality_screener.py -q`

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/signals/quality_screener.py hedge_fund/signals/test_quality_screener.py
git commit -m "Add OpenD-metrics quality screener with Top-N ranking."
```

---

### Task 5: Cursor veto adapter (offline-tested)

**Files:**
- Create: `hedge_fund/llm/cursor_veto.py`
- Create: `hedge_fund/llm/test_cursor_veto.py`

**Interfaces:**
- Consumes: proposed adds/drops, candidate metrics, optional `prompt_fn`
- Produces:

```python
@dataclass(frozen=True)
class VetoDecision:
    veto_adds: tuple[str, ...]
    veto_drops: tuple[str, ...]
    replace: tuple[str, str] | None  # (out, in)

def apply_veto(
    accepted: list[str],
    proposed: list[str],
    *,
    decision: VetoDecision,
) -> list[str]:
    """Return new accepted list; ignore replaces whose 'in' not in proposed∪accepted rule-passers."""

def parse_veto_json(text: str) -> VetoDecision: ...

def cursor_veto_decision(..., prompt_fn=None) -> VetoDecision:
    """If prompt_fn is None and CURSOR_API_KEY missing or import fails → empty veto (no-op)."""
```

- [ ] **Step 1: Tests for parse + apply_veto + no-key fallback**

- [ ] **Step 2: FAIL then implement**

Default `prompt_fn` may call `cursor_sdk.Agent.prompt` only when `HEDGE_FUND_QUALITY_LLM=cursor` and key set; wrap in try/except → no-op decision.

- [ ] **Step 3: PASS**

Run: `python -m pytest hedge_fund/llm/test_cursor_veto.py -q`

- [ ] **Step 4: Commit**

```bash
git add hedge_fund/llm/cursor_veto.py hedge_fund/llm/test_cursor_veto.py
git commit -m "Add Cursor SDK veto adapter with rules-only fallback."
```

---

### Task 6: `quality_hold` model + registry

**Files:**
- Create: `hedge_fund/signals/quality_hold.py`
- Create: `hedge_fund/signals/test_quality_hold.py`
- Modify: `hedge_fund/signals/__init__.py`
- Modify: `hedge_fund/fund/test_spec.py` (approaches + horizons dict)
- Modify: `hedge_fund/tui/shared.py` labels if required by tests

**Interfaces:**
- `QualityHoldModel(QuantModel)` with `investment_approach="long_only"`, `horizon_days=63`
- Constructor args: `universe: list[str]`, `top_n: int = 20`, `use_cursor_veto: bool = False`
- `predict`: call `screen_quality` as_of `date`; optionally run veto between previous accepted (stored on instance) and new screen; emit `value=1.0` for accepted tickers else abstain/0

Note: per-ticker `predict` will re-screen repeatedly — cache accepted set keyed by `(date[:7] or quarter key)` on the instance for the session.

- [ ] **Step 1: Failing tests** (fake data client + equal scores for winners)

- [ ] **Step 2: Implement + register `"quality_hold": QualityHoldModel`**

- [ ] **Step 3: PASS focused tests**

Run: `python -m pytest hedge_fund/signals/test_quality_hold.py hedge_fund/fund/test_spec.py -q`

- [ ] **Step 4: Commit**

```bash
git add hedge_fund/signals/quality_hold.py hedge_fund/signals/test_quality_hold.py hedge_fund/signals/__init__.py hedge_fund/fund/test_spec.py hedge_fund/tui/shared.py
git commit -m "Register quality_hold long-only model with quarterly cache."
```

---

### Task 7: Mandate + universe seed

**Files:**
- Create: `docs/rsi/universes/us50.yaml` (≈50 liquid US large-caps; include prior us20)
- Create: `docs/rsi/mandates/sim-1m-quality.yaml`

Mandate content:

```yaml
schema_version: 2
name: sim-1m-quality
strategies:
  - name: quality-sleeve
    blend: {mode: long_only}
    weight: 1.0
    models:
      - name: quality_hold
risk:
  max_position_pct: 0.25
  max_gross_exposure: 1.0
  max_drawdown_pct: 0.35
costs:
  spread_bps: 5
  commission_per_share: 0.005
  impact_coefficient: 1.0
  min_trade_pct: 0.005
capital: 1000000
rebalance: quarterly
benchmark: SPY
```

- [ ] **Step 1: Write files**

- [ ] **Step 2: Load mandate in a tiny test or REPL**

Run: `python -c "from hedge_fund.fund import load_spec; load_spec('docs/rsi/mandates/sim-1m-quality.yaml'); print('ok')"`  
Expected: `ok`

- [ ] **Step 3: Commit**

```bash
git add docs/rsi/universes/us50.yaml docs/rsi/mandates/sim-1m-quality.yaml
git commit -m "Add us50 universe and quarterly quality mandate template."
```

---

### Task 8: Verification + RSI memory

**Files:**
- Modify: `docs/rsi/state.md`, `docs/rsi/lessons.md`, `docs/rsi/changelog.md`

**Interfaces:** none (research record)

- [ ] **Step 1: Ensure OpenD up; copy mandate to `~/.hedge-fund/mandates/`**

- [ ] **Step 2: Run focused pytest suite**

Run: `python -m pytest hedge_fund/data/test_futu_financials.py hedge_fund/signals/test_quality_screener.py hedge_fund/signals/test_quality_hold.py hedge_fund/llm/test_cursor_veto.py hedge_fund/backtesting/test_fund.py -q`  
Expected: PASS

- [ ] **Step 3: Backtest quality vs baselines (rules-only LLM off)**

```bash
export HEDGE_FUND_DATA_PROVIDER=futu
export HEDGE_FUND_QUALITY_LLM=off
UNI=$(python -c "import yaml; print(','.join(yaml.safe_load(open('docs/rsi/universes/us50.yaml'))['tickers']))")
aihf backtest ~/.hedge-fund/mandates/sim-1m-quality.yaml --universe "$UNI" --start 2021-01-01 --end 2025-12-31 --out /tmp/quality-5y.json
```

Record fund vs SPY; compare narratively to momentum (+207%) and us20 buy-hold (+235%). If OpenD metrics coverage is too thin and book underperforms badly, document as blocked lesson — do not fake numbers.

- [ ] **Step 4: Update `docs/rsi/*` memory**

- [ ] **Step 5: Commit**

```bash
git add docs/rsi/state.md docs/rsi/lessons.md docs/rsi/changelog.md
git commit -m "Record quality long-hold backtest results in RSI memory."
```

---

## Spec coverage check

| Spec requirement | Task |
|------------------|------|
| Futu financials + snapshot discipline | 2–3 (statements + lag; snapshot not used historically) |
| QualityScreener Top N | 4 |
| Cursor veto / replace among rule-passers | 5–6 |
| Quarterly equal-weight long-only mandate | 1, 6, 7 |
| Compare vs momentum / buy-hold | 8 |
| LLM failure → rules-only | 5 |
| No live trading | Global constraints |

## Placeholder scan

No TBD steps; OpenD fixture field names must be aligned once in Task 2 by inspecting one live payload (explicit step, not deferred).
