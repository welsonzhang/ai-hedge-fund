# SPX50 Universe Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a static S&P 500 liquid top-50 universe and rolling-verify the current dual champion on it (optional quality-triple control), without flipping the us20 champion.

**Architecture:** Data-only universe YAML + invariant tests; reuse existing `aihf research verify`. No new signal code. Cross-universe metrics are recorded for research only.

**Tech Stack:** YAML, pytest, Futu OpenD, RSI docs.

**Spec:** `docs/superpowers/specs/2026-12-30-spx50-universe-design.md`

## Global Constraints

- Static SPX weight top-50 snapshot; **GOOGL only** (no GOOG); **BRK.B**; **us20 ⊆ spx50**.
- Do not modify `docs/rsi/mandates/sim-1m.yaml` in this plan.
- Do not treat spx50 self-verify PROMOTE as a us20 production flip.
- Trim OpenD-unpriceable names; document drops.
- Educational / research only; YAGNI — no full SPX, no live reconstitutions.

---

## File map

| Path | Responsibility |
|------|----------------|
| `docs/rsi/universes/spx50.yaml` | Static 50 tickers + header |
| `hedge_fund/data/test_spx50_universe.py` | Invariants |
| `docs/rsi/{state,changelog,lessons}.md` | Verify results |

---

### Task 1: `spx50.yaml` + invariant tests

**Files:**
- Create: `docs/rsi/universes/spx50.yaml`
- Create: `hedge_fund/data/test_spx50_universe.py`

**Interfaces:**
- Produces: YAML `tickers` list of exactly the 50 names from the spec (unless OpenD trim later)

- [ ] **Step 1: Write failing test**

```python
from pathlib import Path
import yaml

_REPO = Path(__file__).resolve().parents[2]
_SPX50 = _REPO / "docs/rsi/universes/spx50.yaml"
_US20 = _REPO / "docs/rsi/universes/us20.yaml"

def test_spx50_universe_invariants():
    assert _SPX50.is_file()
    tickers = yaml.safe_load(_SPX50.read_text())["tickers"]
    us20 = yaml.safe_load(_US20.read_text())["tickers"]
    assert 45 <= len(tickers) <= 55
    assert len(tickers) == len(set(tickers))
    assert "GOOGL" in tickers and "GOOG" not in tickers
    assert "BRK.B" in tickers
    assert set(us20).issubset(set(tickers))
    assert all(t == t.upper() or t == "BRK.B" for t in tickers)
```

(Note: `BRK.B` is uppercase letters with a dot — assert `GOOG not in` and us20 subset is enough; simplify last line to `assert all(isinstance(t, str) for t in tickers)`.)

- [ ] **Step 2: Run test — expect FAIL** (file missing)

`python -m pytest hedge_fund/data/test_spx50_universe.py -v`

- [ ] **Step 3: Create `spx50.yaml`** with header (as-of ~2026-12, Slickcharts SPX weights) and this exact list:

```yaml
# RSI S&P 500 liquid top-50 research universe (static snapshot by index weight).
# As-of: ~2026-12 (Slickcharts / public SPX weights). Not a live reconstitution feed.
# Alphabet: GOOGL only (no GOOG). Includes all of us20.yaml.
tickers:
  - AAPL
  - MSFT
  - NVDA
  - AMZN
  - AVGO
  - META
  - GOOGL
  - TSLA
  - BRK.B
  - LLY
  - WMT
  - V
  - JPM
  - MU
  - AMD
  - XOM
  - JNJ
  - MA
  - CSCO
  - ABBV
  - PLTR
  - COST
  - CVX
  - PANW
  - KO
  - PG
  - GE
  - ORCL
  - MRK
  - HD
  - BAC
  - UNH
  - INTC
  - ANET
  - PM
  - RTX
  - CRWD
  - TMO
  - IBM
  - CAT
  - TXN
  - MS
  - NFLX
  - AMGN
  - WFC
  - AMAT
  - LIN
  - GS
  - DIS
  - LRCX
```

- [ ] **Step 4: pytest PASS**

- [ ] **Step 5: Commit**

```bash
git add docs/rsi/universes/spx50.yaml hedge_fund/data/test_spx50_universe.py
git commit -m "$(cat <<'EOF'
feat: add static SPX50 liquid research universe

S&P 500 top-50 by weight snapshot; us20 subset; GOOGL-only Alphabet.
EOF
)"
```

---

### Task 2: Rolling verify dual on spx50 (+ optional q05) and RSI memory

**Files:**
- Modify: `docs/rsi/state.md`, `changelog.md`, optional `lessons.md`
- Possibly trim: `docs/rsi/universes/spx50.yaml`

- [ ] **Step 1:** Ensure OpenD on `127.0.0.1:11111` (`open -a Futu_OpenD` if needed).

- [ ] **Step 2:** Dual verify

```bash
export HEDGE_FUND_DATA_PROVIDER=futu
export HEDGE_FUND_QUALITY_LLM=off
aihf research verify docs/rsi/mandates/sim-1m.yaml \
  --champion docs/rsi/mandates/sim-1m.yaml \
  --universe docs/rsi/universes/spx50.yaml \
  --slug dual-spx50
```

On missing-close errors: probe/trim offenders, fix test bounds if count drops below 45, re-verify.

- [ ] **Step 3 (optional but preferred):** 

```bash
aihf research verify docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml \
  --champion docs/rsi/mandates/sim-1m.yaml \
  --universe docs/rsi/universes/spx50.yaml \
  --slug triple-q05-spx50
```

- [ ] **Step 4:** Update RSI memory tables (`last_dual_spx50`, optional `last_triple_q05_spx50`). Clear any stale blocked notes. **Do not flip** `sim-1m.yaml`.

- [ ] **Step 5: Commit** memory (+ trim if any)

```bash
git commit -m "$(cat <<'EOF'
docs(rsi): record dual verify on SPX50 universe

EOF
)"
```

---

## Spec coverage

| Spec | Task |
|------|------|
| spx50.yaml + us20 ⊆ + no GOOG | 1 |
| Dual rolling verify on spx50 | 2 |
| Optional q05 on spx50 | 2 |
| No champion flip | 2 |
| OpenD trim | 2 |
