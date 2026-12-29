# NDX100 + Quality Triple Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a static Nasdaq-100 research universe and challenger mandates that append a `quality_hold` sleeve (5% primary, 10% control) onto the current dual champion, then rolling-verify on NDX100 without auto-flipping the champion.

**Architecture:** Data-only + mandate YAML first (no new signal code). `quality_hold` already accepts `top_n` and gets its investable list via backtest `set_universe`. Evaluation uses existing `aihf research verify` with rolling end and `--universe docs/rsi/universes/ndx100.yaml`. RSI memory records outcomes; `sim-1m.yaml` changes only if the flip gate passes and is explicitly accepted.

**Tech Stack:** YAML universes/mandates, `hedge_fund.fund.spec.load_spec`, pytest, Futu OpenD for verify, RSI docs under `docs/rsi/`.

**Spec:** `docs/superpowers/specs/2026-12-29-ndx100-quality-triple-design.md`

## Global Constraints

- Do not overwrite `docs/rsi/mandates/sim-1m.yaml` unless `should_flip_champion` promotes **and** the human accepts.
- Static NDX100 snapshot only — no live reconstitutions.
- Keep **GOOGL**, drop **GOOG**; exclude `ANT`, `SPCX`, `HONA`, `MDLN` from the initial YAML.
- Quality weights: **5%** primary, **10%** control; resid/sa scaled from **0.57 / 0.43**.
- Copy champion resid/sa params: hl=126, lb=137, scale=0.29, tilt=1.0, min_rel_volume=0.4; sa lb=17; top_k 2 and 1.
- `quality_hold` params: `top_n: 10`; `HEDGE_FUND_QUALITY_LLM=off` for gate runs.
- Rebalance **monthly**; risk caps match champion (`max_position_pct=0.43`, `max_adv_pct=0.1`, …).
- Primary verify universe = `ndx100.yaml`; also run q05 once on `us20.yaml` as control.
- Educational / research only — not investment advice; no live trading.
- YAGNI: no sleeve-specific universes, no QQQ residual swap, no weight frontier beyond 5/10.

---

## File map

| Path | Responsibility |
|------|----------------|
| `docs/rsi/universes/ndx100.yaml` | Static NDX100-ish ticker list + as-of header |
| `hedge_fund/data/test_ndx100_universe.py` | Load/validate universe file invariants |
| `docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml` | Challenger 5% quality |
| `docs/rsi/mandates/sim-1m-triple-ndx-q10.yaml` | Control 10% quality |
| `hedge_fund/fund/test_spec.py` (or small new test) | Mandates load via `load_spec` |
| `docs/rsi/state.md` / `changelog.md` / `lessons.md` | Record verify results |

---

### Task 1: Static `ndx100.yaml` + invariant tests

**Files:**
- Create: `docs/rsi/universes/ndx100.yaml`
- Create: `hedge_fund/data/test_ndx100_universe.py`

**Interfaces:**
- Consumes: none
- Produces: YAML with `tickers: [str, …]` loadable like `us20.yaml`; ~96 names after filters

- [ ] **Step 1: Write the failing test**

Create `hedge_fund/data/test_ndx100_universe.py`:

```python
from pathlib import Path

import yaml

_REPO = Path(__file__).resolve().parents[2]
_PATH = _REPO / "docs" / "rsi" / "universes" / "ndx100.yaml"

_FORBIDDEN = {"GOOG", "ANT", "SPCX", "HONA", "MDLN"}


def test_ndx100_universe_file_invariants():
    assert _PATH.is_file(), "ndx100.yaml missing"
    data = yaml.safe_load(_PATH.read_text())
    tickers = data["tickers"]
    assert isinstance(tickers, list)
    assert 90 <= len(tickers) <= 101
    assert len(tickers) == len(set(tickers))
    assert "GOOGL" in tickers
    assert "AAPL" in tickers and "MSFT" in tickers and "NVDA" in tickers
    assert not (_FORBIDDEN & set(tickers))
    assert all(isinstance(t, str) and t == t.upper() for t in tickers)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest hedge_fund/data/test_ndx100_universe.py -v`

Expected: FAIL (`ndx100.yaml missing` or file not found)

- [ ] **Step 3: Create the universe file**

Create `docs/rsi/universes/ndx100.yaml` with this header and ticker list (as-of ~2026-12-28; static research snapshot, not a live feed):

```yaml
# RSI Nasdaq-100 research universe (static snapshot).
# As-of: ~2026-12-28 (Nasdaq NDX weighting list / public constituents).
# Not a live reconstitution feed. Alphabet: GOOGL only (no GOOG).
# Excluded from initial list as likely untradeable / private / noisy: ANT, SPCX, HONA, MDLN.
tickers:
  - ADBE
  - AMD
  - ABNB
  - GOOGL
  - AMZN
  - AEP
  - AMGN
  - ADI
  - AAPL
  - AMAT
  - APP
  - ARM
  - ASML
  - ALAB
  - ADSK
  - ADP
  - AXON
  - BKR
  - BKNG
  - AVGO
  - CDNS
  - CTAS
  - CSCO
  - CCEP
  - CMCSA
  - CEG
  - CPRT
  - COST
  - CRWD
  - CSX
  - DDOG
  - FANG
  - DASH
  - EXC
  - FAST
  - FER
  - FTNT
  - GEHC
  - GM
  - GILD
  - HLT
  - HON
  - IDXX
  - INTC
  - INTU
  - ISRG
  - KDP
  - KMB
  - KLAC
  - LRCX
  - LIN
  - LITE
  - MAR
  - MRVL
  - MELI
  - META
  - MU
  - MSFT
  - MRNA
  - MDLZ
  - MPWR
  - MNST
  - NBIS
  - NFLX
  - NVDA
  - NXPI
  - ORLY
  - PCAR
  - PLTR
  - PANW
  - PAYX
  - PYPL
  - PDD
  - PEP
  - QCOM
  - REGN
  - RKLB
  - ROP
  - ROST
  - SNDK
  - STX
  - SHOP
  - SBUX
  - MSTR
  - SNPS
  - TMUS
  - TTWO
  - TER
  - TSLA
  - TXN
  - TRI
  - VRTX
  - WMT
  - WDC
  - WDAY
  - XEL
```

(Count = 96.)

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest hedge_fund/data/test_ndx100_universe.py -q`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add docs/rsi/universes/ndx100.yaml hedge_fund/data/test_ndx100_universe.py
git commit -m "$(cat <<'EOF'
feat: add static NDX100 research universe

Dated Nasdaq-100 snapshot for RSI verifies; GOOGL-only Alphabet.
EOF
)"
```

---

### Task 2: Challenger mandates q05 / q10 + load_spec tests

**Files:**
- Create: `docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml`
- Create: `docs/rsi/mandates/sim-1m-triple-ndx-q10.yaml`
- Modify: `hedge_fund/fund/test_spec.py` (append two load tests) **or** Create: `hedge_fund/fund/test_ndx_triple_mandates.py`

**Interfaces:**
- Consumes: champion dual params; `quality_hold(top_n=10)`
- Produces: valid `FundSpec` with three sleeves and weights summing to 1.0

- [ ] **Step 1: Write the failing tests**

Create `hedge_fund/fund/test_ndx_triple_mandates.py`:

```python
from pathlib import Path

from hedge_fund.fund.spec import load_spec

_REPO = Path(__file__).resolve().parents[2]
_Q05 = _REPO / "docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml"
_Q10 = _REPO / "docs/rsi/mandates/sim-1m-triple-ndx-q10.yaml"


def test_triple_ndx_q05_loads():
    spec = load_spec(_Q05)
    assert spec.name == "sim-1m-triple-ndx-q05"
    assert spec.rebalance == "monthly"
    assert len(spec.strategies) == 3
    weights = {s.name: s.weight for s in spec.strategies}
    assert weights["residmom-sleeve"] == 0.5415
    assert weights["statarb-sleeve"] == 0.4085
    assert weights["quality-sleeve"] == 0.05
    assert abs(sum(weights.values()) - 1.0) < 1e-9
    q = next(s for s in spec.strategies if s.name == "quality-sleeve")
    assert q.models[0].name == "quality_hold"
    assert q.models[0].params.get("top_n") == 10


def test_triple_ndx_q10_loads():
    spec = load_spec(_Q10)
    assert spec.name == "sim-1m-triple-ndx-q10"
    weights = {s.name: s.weight for s in spec.strategies}
    assert weights["residmom-sleeve"] == 0.513
    assert weights["statarb-sleeve"] == 0.387
    assert weights["quality-sleeve"] == 0.10
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest hedge_fund/fund/test_ndx_triple_mandates.py -v`

Expected: FAIL (files missing / load error)

- [ ] **Step 3: Write both mandate YAMLs**

`docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml`:

```yaml
# Challenger: dual champ params + quality_hold 5% on NDX100 (or us20 control).
# Resid/sa scaled from 0.57/0.43 × 0.95. Do not auto-flip sim-1m.yaml.
benchmark: SPY
capital: 1000000
costs:
  commission_per_share: 0.005
  impact_coefficient: 1.0
  min_trade_pct: 0.005
  spread_bps: 5
name: sim-1m-triple-ndx-q05
rebalance: monthly
risk:
  max_drawdown_pct: 0.35
  max_gross_exposure: 1.0
  max_position_pct: 0.43
  max_adv_pct: 0.1
schema_version: 2
strategies:
- blend:
    mode: long_only
    top_k: 2
  models:
  - name: residual_momentum
    params:
      halflife_days: 126
      lookback_days: 137
      scale: 0.29
      tilt: 1.0
      min_rel_volume: 0.4
  name: residmom-sleeve
  weight: 0.5415
- blend:
    mode: long_only
    top_k: 1
  models:
  - name: stat_arb
    params:
      lookback_days: 17
  name: statarb-sleeve
  weight: 0.4085
- blend:
    mode: long_only
    top_k: 10
  models:
  - name: quality_hold
    params:
      top_n: 10
  name: quality-sleeve
  weight: 0.05
```

`docs/rsi/mandates/sim-1m-triple-ndx-q10.yaml`: same structure with `name: sim-1m-triple-ndx-q10`, weights `0.513` / `0.387` / `0.10`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest hedge_fund/fund/test_ndx_triple_mandates.py hedge_fund/data/test_ndx100_universe.py -q`

Expected: PASS

If `load_spec` rejects `top_n` or weight floats, fix params to match existing `FundSpec` validation (inspect error; do not change champion).

- [ ] **Step 5: Commit**

```bash
git add docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml \
  docs/rsi/mandates/sim-1m-triple-ndx-q10.yaml \
  hedge_fund/fund/test_ndx_triple_mandates.py
git commit -m "$(cat <<'EOF'
feat: add NDX quality triple challenger mandates (5%/10%)

Dual champ sleeves plus quality_hold; champion file untouched.
EOF
)"
```

---

### Task 3: Rolling verify on NDX100 (+ us20 control) and RSI memory

**Files:**
- Modify: `docs/rsi/state.md` (add `last_triple_ndx_q05` / related tables)
- Modify: `docs/rsi/changelog.md` (one cycle row)
- Modify: `docs/rsi/lessons.md` (only if a non-obvious lesson appears)
- Do **not** modify `docs/rsi/mandates/sim-1m.yaml` unless promote is True **and** returns/WF/OOS clearly beat incumbent on the same universe **and** the executor stops for human confirmation before flipping

**Interfaces:**
- Consumes: mandates + `ndx100.yaml` + OpenD
- Produces: research artifacts under `~/.hedge-fund/research/`; memory updates

- [ ] **Step 1: Environment**

```bash
source .venv/bin/activate
export HEDGE_FUND_DATA_PROVIDER=futu
export HEDGE_FUND_QUALITY_LLM=off
nc -z 127.0.0.1 11111 || echo "OpenD down — mark blocked"
```

- [ ] **Step 2: Verify q05 on NDX100**

```bash
aihf research verify docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml \
  --champion docs/rsi/mandates/sim-1m.yaml \
  --universe docs/rsi/universes/ndx100.yaml \
  --slug triple-ndx-q05
```

Record: fund, spy, sharpe, max DD, WF, OOS, promote, each year row (incl. 2026 partial), artifact path.

If OpenD fails on some tickers: trim only those symbols from `ndx100.yaml`, re-run Task 1 test, commit trim with message noting which symbols, then re-verify.

- [ ] **Step 3: Verify q10 on NDX100**

```bash
aihf research verify docs/rsi/mandates/sim-1m-triple-ndx-q10.yaml \
  --champion docs/rsi/mandates/sim-1m.yaml \
  --universe docs/rsi/universes/ndx100.yaml \
  --slug triple-ndx-q10
```

- [ ] **Step 4: Control — q05 on us20**

```bash
aihf research verify docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml \
  --champion docs/rsi/mandates/sim-1m.yaml \
  --universe docs/rsi/universes/us20.yaml \
  --slug triple-ndx-q05-us20
```

- [ ] **Step 5: Update RSI memory**

Append tables to `docs/rsi/state.md` for the three runs. Add a `changelog.md` row. If promote is False (expected if diluted or 2026 still hurts), lesson may be: “5% quality on static NDX100 did not flip dual on rolling window — keep as trial.”

**Do not flip** `sim-1m.yaml` in this task unless all of: `PROMOTE True`, full-sample return ≥ incumbent on NDX100, WF/OOS gates pass, and you pause for explicit human OK in the report.

- [ ] **Step 6: Commit memory (and any YAML trim)**

```bash
git add docs/rsi/state.md docs/rsi/changelog.md docs/rsi/lessons.md \
  docs/rsi/universes/ndx100.yaml
git commit -m "$(cat <<'EOF'
docs(rsi): record NDX100 quality-triple verify results

EOF
)"
```

---

## Spec coverage (self-review)

| Spec requirement | Task |
|------------------|------|
| Static `ndx100.yaml` with as-of / GOOGL / exclusions | Task 1 |
| q05 / q10 challenger mandates | Task 2 |
| Champion params copied; weights 5%/10% | Task 2 |
| quality `top_n=10`; monthly; risk caps | Task 2 |
| Rolling verify on NDX100 | Task 3 |
| us20 control for q05 | Task 3 |
| Memory update; no auto flip | Task 3 |
| `HEDGE_FUND_QUALITY_LLM=off` | Task 3 |

**Placeholder scan:** none intentional.  
**Type consistency:** weights 0.5415/0.4085/0.05 and 0.513/0.387/0.10 match the spec math.
