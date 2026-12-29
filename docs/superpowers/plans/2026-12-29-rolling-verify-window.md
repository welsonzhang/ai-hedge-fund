# Rolling Verify Window Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Roll `aihf research verify` / `gate` default end from frozen `2025-12-31` to `completed_through()`, and derive calendar walk-forward years (including a partial final year) from that window so post-sample underperformance can block flips.

**Architecture:** Extend `walk_forward` with ISO-window year slicing and a `partial` flag on `YearResult`. Thread `start`/`end` through `run_verify` WF calls. Change CLI defaults for verify/gate to omit end → resolve via `completed_through()`. Update RSI skill text. No champion mandate or alpha changes.

**Tech Stack:** Python 3, pytest, existing `hedge_fund.validation.walk_forward`, `hedge_fund.research.verify`, `hedge_fund.data.sessions.completed_through`, argparse CLI in `hedge_fund/run.py`.

**Spec:** `docs/superpowers/specs/2026-12-29-rolling-verify-window-design.md`

## Global Constraints

- Process-only: do not edit `docs/rsi/mandates/sim-1m.yaml` weights/models/risk.
- Do not auto-demote champion or rewrite `last_accepted` solely due to the new window.
- Never silently fall back to `2025-12-31` when `--end` is omitted; use `completed_through()`.
- Explicit `--end 2025-12-31` must still reproduce the old fixed window.
- Keep `*-5y-*.json` artifact naming for scoreboard glob compatibility.
- Educational / research only — not investment advice; no live trading.
- YAGNI: no holdout-only second gate, no paper kill-switch in this plan.

---

## File map

| Path | Responsibility |
|------|----------------|
| `hedge_fund/validation/walk_forward.py` | ISO→year windows; `YearResult.partial`; WF accepts `start`/`end` |
| `hedge_fund/validation/test_walk_forward.py` | Unit tests for windows + partial + legacy year kwargs |
| `hedge_fund/research/verify.py` | Pass window into WF; `YearRow.partial`; format + artifact `start`/`end` |
| `hedge_fund/research/test_verify.py` | Report packaging includes `partial` / format line |
| `hedge_fund/run.py` | verify + gate: default `--end` None → `completed_through()` |
| `hedge_fund/test_run.py` | Assert help/default wiring if cheap; do not require OpenD |
| `.cursor/skills/rsi/SKILL.md` | Document rolling verify window defaults |

---

### Task 1: Calendar windows from ISO start/end + partial YearResult

**Files:**
- Modify: `hedge_fund/validation/walk_forward.py`
- Modify: `hedge_fund/validation/test_walk_forward.py`

**Interfaces:**
- Consumes: existing `YearResult`, `walk_forward_calendar`, `calendar_years`
- Produces:
  - `def year_windows(start: str, end: str) -> list[tuple[int, str, str, bool]]`  
    → `(year, window_start, window_end, partial)` inclusive by calendar year clipped to `[start, end]`; `partial` True iff `window_end != f"{year}-12-31"`
  - `YearResult(..., partial: bool = False)`
  - `walk_forward_calendar(run_year, *, start: str | None = None, end: str | None = None, start_year: int | None = None, end_year: int | None = None)`  
    Prefer ISO `start`/`end` when provided; else legacy `start_year`/`end_year` (default 2021–2025 when only years used as today). Raise `ValueError` if `end < start`.

- [ ] **Step 1: Write the failing tests**

Append to `hedge_fund/validation/test_walk_forward.py`:

```python
from hedge_fund.validation.walk_forward import year_windows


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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest hedge_fund/validation/test_walk_forward.py::test_year_windows_clips_partial_final_year hedge_fund/validation/test_walk_forward.py::test_year_windows_full_years_not_partial hedge_fund/validation/test_walk_forward.py::test_walk_forward_calendar_iso_partial_marks_year_result -v`

Expected: FAIL (import / attribute errors for `year_windows` / `partial`)

- [ ] **Step 3: Implement minimal walk_forward changes**

In `hedge_fund/validation/walk_forward.py`:

```python
@dataclass(frozen=True)
class YearResult:
    year: int
    fund_return: float
    benchmark_return: float
    partial: bool = False
    # beat_benchmark / excess unchanged


def year_windows(start: str, end: str) -> list[tuple[int, str, str, bool]]:
    if end < start:
        raise ValueError("end must be >= start")
    start_year = int(start[:4])
    end_year = int(end[:4])
    rows: list[tuple[int, str, str, bool]] = []
    for year in range(start_year, end_year + 1):
        ws = start if year == start_year else f"{year}-01-01"
        we_full = f"{year}-12-31"
        we = end if year == end_year else we_full
        if we < ws:
            continue
        partial = we != we_full
        rows.append((year, ws, we, partial))
    return rows


def walk_forward_calendar(
    run_year: Callable[[str, str], tuple[float, float]],
    *,
    start: str | None = None,
    end: str | None = None,
    start_year: int | None = None,
    end_year: int | None = None,
) -> WalkForwardReport:
    if start is not None or end is not None:
        if start is None or end is None:
            raise ValueError("start and end must both be provided")
        windows = year_windows(start, end)
    else:
        sy = 2021 if start_year is None else start_year
        ey = 2025 if end_year is None else end_year
        windows = [
            (y, s, e, False) for y, s, e in calendar_years(sy, ey)
        ]
    rows: list[YearResult] = []
    for year, ws, we, partial in windows:
        fund, bench = run_year(ws, we)
        rows.append(
            YearResult(
                year=year,
                fund_return=fund,
                benchmark_return=bench,
                partial=partial,
            )
        )
    return WalkForwardReport(years=tuple(rows))
```

Keep `calendar_years` unchanged for existing tests.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest hedge_fund/validation/test_walk_forward.py -q`

Expected: PASS (all existing + new)

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/validation/walk_forward.py hedge_fund/validation/test_walk_forward.py
git commit -m "$(cat <<'EOF'
feat: derive walk-forward years from ISO window

Include partial final calendar years so verify can roll past 2025.
EOF
)"
```

---

### Task 2: Wire `run_verify` WF to the backtest window + YearRow.partial

**Files:**
- Modify: `hedge_fund/research/verify.py`
- Modify: `hedge_fund/research/test_verify.py`

**Interfaces:**
- Consumes: `walk_forward_calendar(..., start=..., end=...)`, `YearResult.partial`
- Produces: `YearRow` gains `partial: bool = False`; `format_verify_report` appends ` partial` when true; artifact dict includes `"start"` and `"end"`; `run_verify` calls `walk_forward_calendar(run_c, start=start, end=end)` (same for incumbent)

- [ ] **Step 1: Write the failing test**

In `hedge_fund/research/test_verify.py`, extend `_wf` helper to accept optional partial on last year, and add:

```python
def test_format_verify_report_marks_partial_year():
    years = []
    for i in range(5):
        years.append(YearResult(year=2021 + i, fund_return=0.2, benchmark_return=0.15))
    years.append(YearResult(year=2026, fund_return=-0.1, benchmark_return=0.09, partial=True))
    wf = WalkForwardReport(years=tuple(years))
    report = build_verify_report(
        challenger_return=1.0,
        incumbent_return=0.9,
        spy_return=0.5,
        challenger_sharpe=1.0,
        challenger_max_dd=0.2,
        challenger_wf=wf,
        incumbent_wf=wf,
        challenger_oos_beat_rate=1.0,
        incumbent_oos_beat_rate=1.0,
    )
    text = format_verify_report(report)
    assert "2026:" in text and "partial" in text
    assert report.years[-1].partial is True
```

Also update `YearRow` construction in `build_verify_report` expectations: `verify_report_dict` should expose `partial`.

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest hedge_fund/research/test_verify.py::test_format_verify_report_marks_partial_year -v`

Expected: FAIL (`YearRow` / format missing `partial`)

- [ ] **Step 3: Implement verify packaging + WF wiring**

1. Add `partial: bool = False` to `YearRow`.
2. In `build_verify_report`, copy `partial=y.partial` into each `YearRow`.
3. In `format_verify_report`, for each year line:

```python
flag = " partial" if y.partial else ""
lines.append(
    f"  {y.year}: fund={y.fund_return:+.1%} spy={y.benchmark_return:+.1%} "
    f"beat={y.beat}{flag}"
)
```

4. In `run_verify`, replace:

```python
wf_c = walk_forward_calendar(run_c)
wf_m = walk_forward_calendar(run_m)
```

with:

```python
wf_c = walk_forward_calendar(run_c, start=start, end=end)
wf_m = walk_forward_calendar(run_m, start=start, end=end)
```

5. When writing the artifact payload, add:

```python
payload.update({"start": start, "end": end})
```

Keep default args `start: str = "2021-01-01"`, `end: str = "2025-12-31"` on `run_verify` for library callers; CLI will pass the rolling end (Task 3). Do not change flip logic.

- [ ] **Step 4: Run tests**

Run: `python -m pytest hedge_fund/research/test_verify.py hedge_fund/validation/test_walk_forward.py -q`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/research/verify.py hedge_fund/research/test_verify.py
git commit -m "$(cat <<'EOF'
feat: verify WF uses full-sample start/end window

Surface partial calendar years in the report and artifact.
EOF
)"
```

---

### Task 3: CLI defaults — verify and gate roll `end` via `completed_through`

**Files:**
- Modify: `hedge_fund/run.py` (verify + gate argparse and handlers)
- Modify: `hedge_fund/test_run.py` (add a focused unit test for default resolution if a pure helper is extracted; otherwise assert argparse defaults)

**Interfaces:**
- Consumes: `hedge_fund.data.sessions.completed_through`
- Produces: when `args.end is None`, `end = completed_through()` before `run_verify` / `run_distinct_pbo_grid`; help text says default is latest completed session

- [ ] **Step 1: Write the failing test**

Prefer a tiny pure helper next to CLI usage to keep tests OpenD-free. In `hedge_fund/run.py` (module level near other helpers) or inline in research handler:

```python
def resolve_research_end(end: str | None) -> str:
    from hedge_fund.data.sessions import completed_through
    return end if end is not None else completed_through()
```

Add `hedge_fund/test_resolve_research_end.py` or append to `hedge_fund/test_run.py`:

```python
from hedge_fund.run import resolve_research_end  # export from run.py


def test_resolve_research_end_explicit_preserved():
    assert resolve_research_end("2025-12-31") == "2025-12-31"


def test_resolve_research_end_none_uses_completed_through(monkeypatch):
    monkeypatch.setattr(
        "hedge_fund.data.sessions.completed_through",
        lambda now=None: "2026-12-28",
    )
    # If resolve_research_end imports completed_through inside the function,
    # monkeypatch the name it looks up:
    import hedge_fund.run as run_mod
    monkeypatch.setattr(
        run_mod,
        "completed_through",
        lambda now=None: "2026-12-28",
    )
    assert resolve_research_end(None) == "2026-12-28"
```

Adjust monkeypatch target to match the import style chosen in Step 3 (import at top of `run.py` is fine: `from hedge_fund.data.sessions import completed_through` is already used indirectly via backtest path — check existing imports; `completed_through` is already used in `_backtest`).

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest hedge_fund/test_run.py -k resolve_research_end -v`  
(or the new test module path)

Expected: FAIL (`resolve_research_end` missing)

- [ ] **Step 3: Implement CLI wiring**

1. Add `resolve_research_end` as above (reuse existing `completed_through` import in `run.py` if present; otherwise add import).
2. Change gate and verify argparse:

```python
gate.add_argument(
    "--end",
    default=None,
    help="last session YYYY-MM-DD (default: latest completed session)",
)
# start stays default="2021-01-01"

verify.add_argument(
    "--end",
    default=None,
    help="last session YYYY-MM-DD (default: latest completed session)",
)
```

3. In gate handler before `run_distinct_pbo_grid`:

```python
end = resolve_research_end(args.end)
# use end instead of args.end in console + call
```

4. In verify handler before `run_verify`:

```python
end = resolve_research_end(args.end)
report = run_verify(..., start=args.start, end=end, ...)
```

5. Soften verify help `help=` / description from hard-coded “5y … 2025” to “challenger vs champion (rolling window, WF + CPCV + flip)”.

- [ ] **Step 4: Run tests**

Run: `python -m pytest hedge_fund/test_run.py -k "resolve_research_end or research" -q`

Expected: PASS (do not break existing gate test that passes explicit `--end 2025-12-31`)

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/run.py hedge_fund/test_run.py
git commit -m "$(cat <<'EOF'
feat: roll research verify/gate default end to completed_through

Explicit --end 2025-12-31 keeps the legacy fixed window.
EOF
)"
```

---

### Task 4: RSI skill + success smoke

**Files:**
- Modify: `.cursor/skills/rsi/SKILL.md`
- Optional note only in plan execution log (no `state.md` champion rewrite)

**Interfaces:**
- Consumes: new CLI defaults
- Produces: agents stop treating `2025-12-31` as the permanent gate end

- [ ] **Step 1: Update skill verify section**

Replace the “5y verify” blurb defaults with:

```markdown
### Verify gate (alpha/policy slices)

Prefer the packaged gate (full-sample + calendar WF + CPCV OOS + `should_flip_champion` + artifact).
Default window: `2021-01-01` → latest completed session (`completed_through`). Partial current calendar years count in WF.
To reproduce the legacy fixed window: `--end 2025-12-31`.

```bash
aihf research verify docs/rsi/mandates/<challenger>.yaml \
  --slug <short-slug>
# optional: --champion docs/rsi/mandates/sim-1m.yaml
# optional: --universe docs/rsi/universes/us20.yaml
# optional: --end 2025-12-31   # legacy fixed window
```
```

Leave the fallback `aihf backtest` smoke example as an explicit fixed window (or update its `--end` comment to say “example fixed window”).

- [ ] **Step 2: Run focused unit suite (no OpenD required)**

Run:

```bash
python -m pytest \
  hedge_fund/validation/test_walk_forward.py \
  hedge_fund/research/test_verify.py \
  hedge_fund/test_run.py -k "resolve_research_end or research_gate or verify" \
  -q
```

Expected: PASS

- [ ] **Step 3: Optional OpenD smoke (if OpenD up)**

```bash
export HEDGE_FUND_DATA_PROVIDER=futu
aihf research verify docs/rsi/mandates/sim-1m.yaml \
  --champion docs/rsi/mandates/sim-1m.yaml \
  --slug rolling-window-smoke \
  --end 2026-12-28
```

Expected: report includes a `2026:` line with `partial` (if end ≠ Dec 31) and `beat=False` for current champion vs SPY on that year. Do **not** flip champion or edit mandate. If OpenD is down, skip and note in the PR.

- [ ] **Step 4: Commit**

```bash
git add .cursor/skills/rsi/SKILL.md
git commit -m "$(cat <<'EOF'
docs(skill): RSI verify uses rolling end through completed_through

EOF
)"
```

---

## Spec coverage (self-review)

| Spec requirement | Task |
|------------------|------|
| Default end = `completed_through()` | Task 3 |
| WF years from start/end; partial final year | Task 1 |
| Partial counts in `n_beat` / flip unchanged | Task 1–2 (`should_flip_champion` untouched) |
| `--end 2025-12-31` reproducibility | Task 3 |
| Keep `-5y-` artifact slug pattern | Task 2 (no rename) |
| Artifact `start`/`end` nice-to-have | Task 2 |
| RSI skill text | Task 4 |
| No champion mandate change | Global constraint / no task edits it |
| Fail loud / no silent 2025 fallback | Task 3 |

**Placeholder scan:** none intentional.  
**Type consistency:** `YearResult.partial` → `YearRow.partial` → format flag; `year_windows` → `walk_forward_calendar` → `run_verify`.
