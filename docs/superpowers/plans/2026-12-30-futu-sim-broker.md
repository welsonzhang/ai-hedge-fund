# Futu SIMULATE Broker Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `FutuSimBroker` so paper mode can execute against Futu US `TrdEnv.SIMULATE` via OpenD, selectable from deploy/tick, without enabling live trading.

**Architecture:** New `Broker` implementation talks to OpenD through an injectable trade session (real `OpenSecTradeContext` in prod, fake in tests). `DeployedFund.broker` gains `"futu_sim"`; `tick`/`redo`/`deploy` construct the right broker. `advance` is untouched. REAL is construct-time forbidden.

**Tech Stack:** Python 3, `futu-api`, existing `Broker` protocol, pytest, YAML `fund.yaml`.

**Spec:** `docs/superpowers/specs/2026-12-30-futu-sim-broker-design.md`

## Global Constraints

- `TrdEnv.SIMULATE` only — refuse `REAL` at construction.
- Broker contract: complete fill or raise; no partial fills returned.
- US securities only; reuse `to_futu_code` / `from_futu_code`.
- Fill price = Futu average; do **not** apply `TradingCosts` on the futu_sim path.
- Poll fill ≤30s at 0.5s interval; then cancel + raise.
- Deploy gate: empty sim positions and `cash == spec.capital`.
- Default broker remains `"paper"`; existing paper tests must stay green.
- YAGNI: no live broker, no auto redo reverse-orders, no non-US markets.
- Educational / research only.

---

## File map

| Path | Responsibility |
|------|----------------|
| `hedge_fund/brokers/futu_sim.py` | `FutuSimBroker` + `FutuTradeSession` (OpenD wrapper) |
| `hedge_fund/brokers/test_futu_sim.py` | Unit tests with fake session |
| `hedge_fund/brokers/__init__.py` | Export `FutuSimBroker` |
| `hedge_fund/paper/deployed.py` | `broker` literal, `acc_id`, deploy gate |
| `hedge_fund/paper/tick.py` | Select broker; futu_sim redo gate |
| `hedge_fund/paper/test_futu_sim_deploy.py` | Deploy/tick wiring with fake session |
| `hedge_fund/run.py` | CLI `--broker` / `--acc-id` for `paper create` |
| `VISION.md` + `hedge_fund/paper/__init__.py` + `hedge_fund/README.md` | Note futu_sim option |

---

### Task 1: `FutuSimBroker` skeleton — SIMULATE lock, positions, cash

**Files:**
- Create: `hedge_fund/brokers/futu_sim.py`
- Create: `hedge_fund/brokers/test_futu_sim.py`
- Modify: `hedge_fund/brokers/__init__.py`

**Interfaces:**
- Produces:
  - `class FutuTradeSession` — injectable; methods used by broker (see Step 3)
  - `class FutuSimBroker`:
    - `__init__(self, session: FutuTradeSession, *, acc_id: int)`
    - `positions(self) -> dict[str, Position]`
    - `cash(self) -> float`
    - `place_order(self, order: Order) -> Fill` (stub raising `NotImplementedError` until Task 2)

- [ ] **Step 1: Write failing tests**

```python
# hedge_fund/brokers/test_futu_sim.py
from __future__ import annotations

import pytest

from hedge_fund.brokers.futu_sim import FutuSimBroker, OpenDTradeSession
from hedge_fund.brokers.models import Order


class FakeSession:
    """Minimal stand-in for FutuTradeSession Protocol."""

    def __init__(self, *, cash: float = 100_000.0, shares: dict[str, int] | None = None):
        self._cash = cash
        self._shares = dict(shares or {})
        self.closed = False

    def cash(self, acc_id: int) -> float:
        return self._cash

    def positions(self, acc_id: int) -> dict[str, int]:
        return {t: s for t, s in self._shares.items() if s != 0}

    def place_limit(self, *, code: str, side: str, qty: int, price: float, acc_id: int) -> str:
        raise NotImplementedError

    def wait_filled(self, order_id: str, *, acc_id: int, timeout_s: float = 30.0) -> tuple[float, int]:
        raise NotImplementedError

    def cancel(self, order_id: str, *, acc_id: int) -> None:
        pass

    def close(self) -> None:
        self.closed = True


def test_positions_and_cash_use_bare_tickers():
    session = FakeSession(cash=50_000.0, shares={"AAPL": 10, "MSFT": -5})
    broker = FutuSimBroker(session, acc_id=1)
    assert broker.cash() == 50_000.0
    assert {t: p.shares for t, p in broker.positions().items()} == {"AAPL": 10, "MSFT": -5}


def test_refuses_real_env_on_live_session_factory():
    with pytest.raises(ValueError, match="SIMULATE"):
        OpenDTradeSession.connect(host="127.0.0.1", port=11111, trd_env="REAL")
```

- [ ] **Step 2: Run tests — expect FAIL** (module missing)

```bash
python -m pytest hedge_fund/brokers/test_futu_sim.py -v
```

Expected: `ModuleNotFoundError` or import error for `futu_sim`.

- [ ] **Step 3: Implement skeleton**

Keep two types clear:
- `FutuTradeSession` — `typing.Protocol` (what `FutuSimBroker` depends on)
- `OpenDTradeSession` — real OpenD wrapper with `classmethod connect(...)` that **raises `ValueError` if `trd_env != "SIMULATE"` before opening a socket**

```python
# hedge_fund/brokers/futu_sim.py
"""FutuSimBroker — Broker backed by Futu OpenD TrdEnv.SIMULATE (US)."""

from __future__ import annotations

import os
import time
from math import isfinite
from typing import Protocol

from hedge_fund.brokers.models import Fill, Order, Position
from hedge_fund.data.futu_client import (
    DEFAULT_HOST,
    DEFAULT_PORT,
    FUTU_HOST_ENV,
    FUTU_PORT_ENV,
    from_futu_code,
    to_futu_code,
)

FILL_TIMEOUT_S = 30.0
FILL_POLL_S = 0.5
BUY_SLIP_MULT = 1.005
SELL_SLIP_MULT = 0.995
MIN_TICK = 0.01


class FutuTradeSession(Protocol):
    def cash(self, acc_id: int) -> float: ...
    def positions(self, acc_id: int) -> dict[str, int]: ...
    def place_limit(
        self, *, code: str, side: str, qty: int, price: float, acc_id: int,
    ) -> str: ...
    def wait_filled(
        self, order_id: str, *, acc_id: int, timeout_s: float = FILL_TIMEOUT_S,
    ) -> tuple[float, int]: ...
    def cancel(self, order_id: str, *, acc_id: int) -> None: ...
    def close(self) -> None: ...


class OpenDTradeSession:
    """Real OpenD OpenSecTradeContext wrapper. Hard-locks SIMULATE."""

    def __init__(self, ctx, *, trd_env) -> None:
        from futu import TrdEnv
        if trd_env != TrdEnv.SIMULATE:
            ctx.close()
            raise ValueError("FutuSimBroker only supports TrdEnv.SIMULATE")
        self._ctx = ctx
        self._trd_env = trd_env

    def __enter__(self) -> OpenDTradeSession:
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    @classmethod
    def connect(
        cls,
        host: str | None = None,
        port: int | None = None,
        trd_env: str = "SIMULATE",
    ) -> OpenDTradeSession:
        from futu import OpenSecTradeContext, TrdEnv, TrdMarket

        if str(trd_env).upper() != "SIMULATE":
            raise ValueError("FutuSimBroker only supports TrdEnv.SIMULATE")
        host = host or os.environ.get(FUTU_HOST_ENV, DEFAULT_HOST)
        port = port if port is not None else int(os.environ.get(FUTU_PORT_ENV, DEFAULT_PORT))
        ctx = OpenSecTradeContext(host=host, port=port, filter_trdmarket=TrdMarket.US)
        return cls(ctx, trd_env=TrdEnv.SIMULATE)

    def cash(self, acc_id: int) -> float:
        from futu import RET_OK
        ret, data = self._ctx.accinfo_query(
            trd_env=self._trd_env, acc_id=acc_id, refresh_cache=True,
        )
        if ret != RET_OK:
            raise RuntimeError(f"accinfo_query failed: {data}")
        row = data.iloc[0]
        for key in ("cash", "us_cash", "usd_cash", "avl_withdrawal_cash"):
            if key in data.columns:
                return float(row[key])
        raise RuntimeError(f"accinfo_query: no cash column in {list(data.columns)}")

    def positions(self, acc_id: int) -> dict[str, int]:
        from futu import RET_OK
        ret, data = self._ctx.position_list_query(
            trd_env=self._trd_env, acc_id=acc_id, refresh_cache=True,
        )
        if ret != RET_OK:
            raise RuntimeError(f"position_list_query failed: {data}")
        if data is None or getattr(data, "empty", True):
            return {}
        out: dict[str, int] = {}
        for _, row in data.iterrows():
            ticker = from_futu_code(str(row["code"]))
            qty = int(row["qty"])
            if qty != 0:
                out[ticker] = qty
        return out

    def place_limit(self, *, code: str, side: str, qty: int, price: float, acc_id: int) -> str:
        from futu import RET_OK, TrdSide, OrderType
        trd_side = TrdSide.BUY if side == "buy" else TrdSide.SELL
        ret, data = self._ctx.place_order(
            price=float(price), qty=int(qty), code=code, trd_side=trd_side,
            order_type=OrderType.NORMAL, trd_env=self._trd_env, acc_id=acc_id,
        )
        if ret != RET_OK:
            raise RuntimeError(f"place_order failed: {data}")
        return str(data.iloc[0]["order_id"])

    def wait_filled(
        self, order_id: str, *, acc_id: int, timeout_s: float = FILL_TIMEOUT_S,
    ) -> tuple[float, int]:
        from futu import RET_OK
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            ret, data = self._ctx.order_list_query(
                order_id=order_id, trd_env=self._trd_env, acc_id=acc_id, refresh_cache=True,
            )
            if ret != RET_OK:
                raise RuntimeError(f"order_list_query failed: {data}")
            if data is None or getattr(data, "empty", True):
                time.sleep(FILL_POLL_S)
                continue
            row = data.iloc[0]
            status = str(row.get("order_status", row.get("status", ""))).upper()
            dealt_qty = int(float(row.get("dealt_qty", 0) or 0))
            qty = int(float(row.get("qty", 0) or 0))
            avg = float(row.get("dealt_avg_price", 0) or 0)
            if "FILL" in status and dealt_qty == qty and qty > 0:
                return avg, dealt_qty
            if status in {"CANCELLED_ALL", "FAILED", "DISABLED", "DELETED"}:
                raise RuntimeError(f"order {order_id} ended with status {status}")
            time.sleep(FILL_POLL_S)
        raise TimeoutError(f"order {order_id} not filled within {timeout_s}s")

    def cancel(self, order_id: str, *, acc_id: int) -> None:
        from futu import RET_OK, ModifyOrderOp
        ret, data = self._ctx.modify_order(
            modify_order_op=ModifyOrderOp.CANCEL, order_id=order_id, qty=0, price=0,
            trd_env=self._trd_env, acc_id=acc_id,
        )
        if ret != RET_OK:
            raise RuntimeError(f"cancel failed: {data}")

    def close(self) -> None:
        self._ctx.close()


class FutuSimBroker:
    def __init__(self, session: FutuTradeSession, *, acc_id: int) -> None:
        if int(acc_id) <= 0:
            raise ValueError("acc_id must be a positive int")
        self._session = session
        self._acc_id = int(acc_id)

    def positions(self) -> dict[str, Position]:
        shares = self._session.positions(self._acc_id)
        return {t: Position(ticker=t, shares=s) for t, s in shares.items() if s != 0}

    def cash(self) -> float:
        return float(self._session.cash(self._acc_id))

    def place_order(self, order: Order) -> Fill:
        raise NotImplementedError("Task 2")
```

Update the REAL refusal test to call `OpenDTradeSession.connect(..., trd_env="REAL")` (not `FutuTradeSession`).

- [ ] **Step 4: Export and run tests**

Update `hedge_fund/brokers/__init__.py` to export `FutuSimBroker` and `OpenDTradeSession`.

```bash
python -m pytest hedge_fund/brokers/test_futu_sim.py::test_positions_and_cash_use_bare_tickers hedge_fund/brokers/test_futu_sim.py::test_refuses_real_env_on_live_session_factory -v
```

Expected: PASS (REAL path raises before `OpenSecTradeContext`).

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/brokers/futu_sim.py hedge_fund/brokers/test_futu_sim.py hedge_fund/brokers/__init__.py
git commit -m "feat(brokers): add FutuSimBroker positions/cash with SIMULATE lock"
```

---

### Task 2: `place_order` — aggressive limit, poll, Fill or raise

**Files:**
- Modify: `hedge_fund/brokers/futu_sim.py`
- Modify: `hedge_fund/brokers/test_futu_sim.py`

**Interfaces:**
- Consumes: Task 1 session methods
- Produces: `FutuSimBroker.place_order(order: Order) -> Fill`
- Helper: `limit_price(side: str, ref: float) -> float`

- [ ] **Step 1: Write failing tests**

```python
def limit_price_cases():
    from hedge_fund.brokers.futu_sim import limit_price
    assert limit_price("buy", 100.0) == max(100.0 * 1.005, 100.0 + 0.01)
    assert limit_price("sell", 100.0) == min(100.0 * 0.995, 100.0 - 0.01)


class FillSession(FakeSession):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.orders = []
        self.cancelled = []

    def place_limit(self, *, code, side, qty, price, acc_id):
        self.orders.append((code, side, qty, price, acc_id))
        return "oid-1"

    def wait_filled(self, order_id, *, acc_id, timeout_s=30.0):
        return 100.25, 10  # avg, qty


def test_place_order_returns_futu_avg_fill():
    session = FillSession(cash=100_000)
    broker = FutuSimBroker(session, acc_id=42)
    fill = broker.place_order(Order(ticker="AAPL", side="buy", quantity=10, price=100.0))
    assert fill.ticker == "AAPL"
    assert fill.side == "buy"
    assert fill.quantity == 10
    assert fill.price == 100.25
    code, side, qty, price, acc = session.orders[0]
    assert code == "US.AAPL" and side == "buy" and qty == 10 and acc == 42
    assert price == max(100.0 * 1.005, 100.01)


class TimeoutSession(FillSession):
    def wait_filled(self, order_id, *, acc_id, timeout_s=30.0):
        raise TimeoutError("not filled")

    def cancel(self, order_id, *, acc_id):
        self.cancelled.append(order_id)


def test_timeout_cancels_and_raises():
    session = TimeoutSession()
    broker = FutuSimBroker(session, acc_id=1)
    with pytest.raises(TimeoutError):
        broker.place_order(Order(ticker="AAPL", side="buy", quantity=1, price=100.0))
    assert session.cancelled == ["oid-1"]


def test_invalid_price_raises_without_placing():
    session = FillSession()
    broker = FutuSimBroker(session, acc_id=1)
    with pytest.raises(ValueError, match="price"):
        broker.place_order(Order(ticker="AAPL", side="buy", quantity=1, price=float("nan")))
    assert session.orders == []
```

- [ ] **Step 2: Run — expect FAIL** on `place_order` / `limit_price`

```bash
python -m pytest hedge_fund/brokers/test_futu_sim.py -v
```

- [ ] **Step 3: Implement `limit_price` + `place_order`**

```python
def limit_price(side: str, ref: float) -> float:
    if side == "buy":
        return max(ref * BUY_SLIP_MULT, ref + MIN_TICK)
    return min(ref * SELL_SLIP_MULT, ref - MIN_TICK)


class FutuSimBroker:
    ...
    def place_order(self, order: Order) -> Fill:
        if not isfinite(order.price) or order.price <= 0:
            raise ValueError(
                f"cannot fill {order.ticker} at price {order.price} — "
                "the caller must price every order"
            )
        code = to_futu_code(order.ticker)
        px = limit_price(order.side, order.price)
        order_id = self._session.place_limit(
            code=code, side=order.side, qty=order.quantity, price=px, acc_id=self._acc_id,
        )
        try:
            avg, dealt = self._session.wait_filled(order_id, acc_id=self._acc_id)
        except Exception:
            try:
                self._session.cancel(order_id, acc_id=self._acc_id)
            except Exception:
                pass
            raise
        if dealt != order.quantity:
            try:
                self._session.cancel(order_id, acc_id=self._acc_id)
            except Exception:
                pass
            raise RuntimeError(
                f"partial fill for {order.ticker}: dealt {dealt} of {order.quantity}"
            )
        return Fill(
            ticker=order.ticker, side=order.side, quantity=order.quantity, price=float(avg),
        )
```

- [ ] **Step 4: Run tests — expect PASS**

```bash
python -m pytest hedge_fund/brokers/test_futu_sim.py -v
```

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/brokers/futu_sim.py hedge_fund/brokers/test_futu_sim.py
git commit -m "feat(brokers): FutuSimBroker place_order with poll-to-fill"
```

---

### Task 3: Deploy — `broker: futu_sim`, `acc_id`, capital gate

**Files:**
- Modify: `hedge_fund/paper/deployed.py`
- Create: `hedge_fund/paper/test_futu_sim_deploy.py`

**Interfaces:**
- Consumes: `OpenDTradeSession` / injectable session factory
- Produces:
  - `DeployedFund.broker: Literal["paper", "futu_sim"]`
  - `DeployedFund.acc_id: int | None = None`
  - `deploy(name, spec, universe, *, root, broker="paper", acc_id=None, trade_session=None) -> Path`
  - For `futu_sim`: no `broker.json`; persist `acc_id`; refuse non-empty positions or cash ≠ capital

- [ ] **Step 1: Write failing tests**

```python
# hedge_fund/paper/test_futu_sim_deploy.py
import yaml
import pytest
from hedge_fund.fund import FundSpec
from hedge_fund.paper.deployed import deploy, load_deployed, BROKER_FILE


def _spec(capital=100_000.0):
    # Match hedge_fund/paper/test_tick.py FundSpec shape (strategies + risk required).
    return FundSpec(
        schema_version=2,
        name="sim",
        strategies=[{"name": "solo", "models": [{"name": "a"}], "blend": {"mode": "long_short"}}],
        risk={"max_position_pct": 1, "max_gross_exposure": 1},
        capital=capital,
        costs={"spread_bps": 0, "commission_per_share": 0},
    )


class GateSession:
    def __init__(self, cash, shares=None):
        self._cash = cash
        self._shares = dict(shares or {})
    def cash(self, acc_id): return self._cash
    def positions(self, acc_id): return dict(self._shares)
    def close(self): pass


def test_deploy_futu_sim_writes_fund_yaml_without_broker_json(tmp_path):
    session = GateSession(cash=100_000.0)
    directory = deploy(
        "futu-alpha", _spec(), ["AAPL"], root=tmp_path,
        broker="futu_sim", acc_id=99, trade_session=session,
    )
    deployed = load_deployed(directory)
    assert deployed.broker == "futu_sim"
    assert deployed.acc_id == 99
    assert not (directory / BROKER_FILE).exists()
    raw = yaml.safe_load((directory / "fund.yaml").read_text())
    assert raw["broker"] == "futu_sim" and raw["acc_id"] == 99


def test_deploy_futu_sim_refuses_nonempty_book(tmp_path):
    session = GateSession(cash=100_000.0, shares={"AAPL": 1})
    with pytest.raises(ValueError, match="positions"):
        deploy(
            "x", _spec(), ["AAPL"], root=tmp_path,
            broker="futu_sim", acc_id=1, trade_session=session,
        )


def test_deploy_futu_sim_refuses_cash_mismatch(tmp_path):
    session = GateSession(cash=999_999.0)
    with pytest.raises(ValueError, match="capital"):
        deploy(
            "y", _spec(100_000.0), ["AAPL"], root=tmp_path,
            broker="futu_sim", acc_id=1, trade_session=session,
        )


def test_deploy_paper_still_creates_broker_json(tmp_path):
    directory = deploy("paper-a", _spec(), ["AAPL"], root=tmp_path)
    assert load_deployed(directory).broker == "paper"
    assert (directory / BROKER_FILE).is_file()
```

Adjust `_spec(...)` fields to match the real `FundSpec` required fields used in `hedge_fund/paper/test_tick.py` (copy that fixture shape exactly).

- [ ] **Step 2: Run — expect FAIL**

```bash
python -m pytest hedge_fund/paper/test_futu_sim_deploy.py -v
```

- [ ] **Step 3: Extend `DeployedFund` + `deploy`**

```python
# In deployed.py — sketch

class DeployedFund(BaseModel):
    ...
    broker: Literal["paper", "futu_sim"] = "paper"
    acc_id: int | None = None

def deploy(
    name: str, spec: FundSpec, universe: list[str], *, root: Path = PAPER_DIR,
    broker: Literal["paper", "futu_sim"] = "paper",
    acc_id: int | None = None,
    trade_session=None,
) -> Path:
    validate_fund_name(name)
    universe = normalize_universe(universe)
    directory = Path(root) / name
    if directory.exists():
        raise FileExistsError(...)
    if broker == "futu_sim":
        if acc_id is None:
            raise ValueError("futu_sim deploy requires acc_id")
        session = trade_session
        own_session = session is None
        if own_session:
            from hedge_fund.brokers.futu_sim import OpenDTradeSession
            session = OpenDTradeSession.connect()
        try:
            shares = session.positions(acc_id)
            cash = session.cash(acc_id)
        finally:
            if own_session:
                session.close()
        if shares:
            raise ValueError(
                f"futu_sim account {acc_id} has positions {shares}; "
                "reset the sim account or use an empty one"
            )
        if float(cash) != float(spec.capital):
            raise ValueError(
                f"futu_sim cash {cash} != mandate capital {spec.capital}; "
                "align the sim account or change capital"
            )
        deployed = DeployedFund(
            name=name, spec=spec, universe=universe,
            broker="futu_sim", acc_id=int(acc_id),
            created=_date.today().isoformat(),
        )
        directory.mkdir(parents=True)
        (directory / FUND_FILE).write_text(yaml.safe_dump(deployed.model_dump(), sort_keys=False))
        Ledger(directory).init()
        return directory

    # existing paper path unchanged
    deployed = DeployedFund(
        name=name, spec=spec, universe=universe, created=_date.today().isoformat(),
    )
    ...
```

- [ ] **Step 4: Run tests — expect PASS** (also re-run paper deploy tests)

```bash
python -m pytest hedge_fund/paper/test_futu_sim_deploy.py hedge_fund/paper/test_tick.py::test_deploy_lays_out_the_fund_directory -v
```

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/paper/deployed.py hedge_fund/paper/test_futu_sim_deploy.py
git commit -m "feat(paper): deploy futu_sim funds with acc_id and capital gate"
```

---

### Task 4: Tick / redo select `FutuSimBroker`

**Files:**
- Modify: `hedge_fund/paper/tick.py`
- Modify: `hedge_fund/paper/test_futu_sim_deploy.py` (or `test_tick` helpers)

**Interfaces:**
- Produces: `_open_broker(deployed, directory) -> Broker`
- `redo`: if `broker == "futu_sim"`, open session, compare positions/cash to `before`; mismatch → `ValueError`; do not call `PaperBroker.restore`

- [ ] **Step 1: Write failing tests**

```python
def test_open_broker_futu_sim_uses_session(tmp_path, monkeypatch):
    from hedge_fund.paper import tick as tick_mod
    from hedge_fund.brokers.futu_sim import FutuSimBroker
    session = GateSession(cash=100_000.0)
    directory = deploy(
        "f1", _spec(), ["AAPL"], root=tmp_path,
        broker="futu_sim", acc_id=7, trade_session=session,
    )
    deployed = load_deployed(directory)
    broker = tick_mod._open_broker(deployed, directory, trade_session=session)
    assert isinstance(broker, FutuSimBroker)
    assert broker.cash() == 100_000.0


def test_redo_futu_sim_refuses_when_book_drifted(tmp_path):
    session = GateSession(cash=100_000.0, shares={"AAPL": 3})
    directory = deploy(
        "f2", _spec(), ["AAPL"], root=tmp_path,
        broker="futu_sim", acc_id=7, trade_session=GateSession(cash=100_000.0),
    )
    # Simulate a ledger with one session somehow, or unit-test the gate helper:
    from hedge_fund.paper.tick import _assert_futu_matches
    with pytest.raises(ValueError, match="redo"):
        _assert_futu_matches(
            session, acc_id=7, cash=100_000.0, positions={},
        )
```

Prefer a small pure helper `_assert_futu_matches(session, acc_id, cash, positions)` tested directly; wire `redo` to call it with `before.cash` / `before.positions`.

- [ ] **Step 2: Run — expect FAIL**

```bash
python -m pytest hedge_fund/paper/test_futu_sim_deploy.py -v -k "open_broker or redo"
```

- [ ] **Step 3: Implement helpers and wire `_run` / `redo`**

```python
# tick.py

def _open_broker(deployed, directory, trade_session=None):
    if deployed.broker == "paper":
        return PaperBroker(directory / BROKER_FILE, deployed.spec.costs)
    if deployed.broker == "futu_sim":
        if deployed.acc_id is None:
            raise ValueError(f"{deployed.name}: futu_sim fund missing acc_id")
        from hedge_fund.brokers.futu_sim import FutuSimBroker, OpenDTradeSession
        session = trade_session or OpenDTradeSession.connect()
        return FutuSimBroker(session, acc_id=deployed.acc_id)
    raise ValueError(f"unknown broker {deployed.broker!r}")


def _assert_futu_matches(session, *, acc_id: int, cash: float, positions: dict[str, int]) -> None:
    got_shares = session.positions(acc_id)
    got_cash = session.cash(acc_id)
    want_shares = {t: s for t, s in positions.items() if s != 0}
    if got_shares != want_shares or float(got_cash) != float(cash):
        raise ValueError(
            f"futu_sim redo refused: broker shares={got_shares} cash={got_cash} "
            f"!= ledger shares={want_shares} cash={cash}; align the sim account manually"
        )
```

In `_run`, replace `PaperBroker(...)` with `_open_broker(...)`.

In `redo`, branch:

```python
if deployed.broker == "paper":
    PaperBroker.restore(...)
elif deployed.broker == "futu_sim":
    from hedge_fund.brokers.futu_sim import OpenDTradeSession
    session = OpenDTradeSession.connect()  # tests inject via optional arg later
    try:
        _assert_futu_matches(
            session, acc_id=deployed.acc_id,
            cash=before.cash, positions=before.positions,
        )
    finally:
        session.close()
else:
    raise ValueError(...)
```

For testability, add optional `trade_session=` to `redo` / `_run` the same way as deploy (default `None` → live connect). Keep the public signature backward compatible with kwargs.

- [ ] **Step 4: Run paper + futu wiring tests**

```bash
python -m pytest hedge_fund/paper/test_futu_sim_deploy.py hedge_fund/paper/test_tick.py -v
```

Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
git add hedge_fund/paper/tick.py hedge_fund/paper/test_futu_sim_deploy.py
git commit -m "feat(paper): wire futu_sim into tick and gated redo"
```

---

### Task 5: CLI — `aihf paper create --broker futu_sim --acc-id`

**Files:**
- Modify: `hedge_fund/run.py` (paper create argparse + `_paper` create branch)

**Interfaces:**
- Produces: `--broker {paper,futu_sim}` default `paper`; `--acc-id INT` required when futu_sim

- [ ] **Step 1: Find existing paper create parser and add flags**

Locate where `paper create` subparser is defined in `run.py`. Add:

```python
create.add_argument("--broker", choices=["paper", "futu_sim"], default="paper")
create.add_argument("--acc-id", type=int, default=None)
```

In `_paper` create branch:

```python
if args.broker == "futu_sim" and args.acc_id is None:
    parser.error("--acc-id is required when --broker futu_sim")
directory = deploy(
    args.name, spec, universe, root=PAPER_DIR,
    broker=args.broker, acc_id=args.acc_id,
)
```

- [ ] **Step 2: Smoke-check help**

```bash
python -m hedge_fund.run paper create --help
```

Expected: help lists `--broker` and `--acc-id`.

- [ ] **Step 3: Commit**

```bash
git add hedge_fund/run.py
git commit -m "feat(cli): paper create --broker futu_sim --acc-id"
```

---

### Task 6: Docs

**Files:**
- Modify: `VISION.md` (paper line notes Futu SIMULATE option)
- Modify: `hedge_fund/paper/__init__.py` docstring (`broker.json` only for paper broker)
- Modify: `hedge_fund/README.md` brokers row

- [ ] **Step 1: Edit copy**

VISION paper line — clarify paper broker may be local `PaperBroker` or `FutuSimBroker` (OpenD SIMULATE); live remains separate and opt-in.

`paper/__init__.py` — document `fund.yaml` `broker: paper|futu_sim`; `broker.json` only when paper.

README brokers — mention `FutuSimBroker` (SIMULATE only).

- [ ] **Step 2: Commit**

```bash
git add VISION.md hedge_fund/paper/__init__.py hedge_fund/README.md
git commit -m "docs: note Futu SIMULATE as optional paper broker"
```

---

### Task 7: Optional live integration test (skipped by default)

**Files:**
- Modify: `hedge_fund/brokers/test_futu_sim.py`

- [ ] **Step 1: Add skipped test**

```python
import os
import pytest

@pytest.mark.skipif(
    os.environ.get("HEDGE_FUND_FUTU_SIM_LIVE") != "1",
    reason="set HEDGE_FUND_FUTU_SIM_LIVE=1 with OpenD + empty US sim account",
)
def test_live_sim_round_trip_tiny_order():
    from hedge_fund.brokers.futu_sim import OpenDTradeSession, FutuSimBroker
    acc_id = int(os.environ["FUTU_ACC_ID"])
    with OpenDTradeSession.connect() as session:  # add context manager __enter__/__exit__ if missing
        broker = FutuSimBroker(session, acc_id=acc_id)
        before_cash = broker.cash()
        # Do not place if positions already non-empty beyond cash check — just read
        assert before_cash > 0
        _ = broker.positions()
```

Prefer read-only live smoke in v1 (positions/cash) to avoid polluting sim books in CI accidents. Full place_order live stays manual.

Add `__enter__` / `__exit__` on `OpenDTradeSession` delegating to `close`.

- [ ] **Step 2: Default CI**

```bash
python -m pytest hedge_fund/brokers/test_futu_sim.py hedge_fund/paper/test_futu_sim_deploy.py -v
```

Expected: live test SKIPPED; others PASS.

- [ ] **Step 3: Commit**

```bash
git add hedge_fund/brokers/futu_sim.py hedge_fund/brokers/test_futu_sim.py
git commit -m "test(brokers): optional OpenD live smoke for futu_sim"
```

---

## Self-review (plan vs spec)

| Spec requirement | Task |
|------------------|------|
| `FutuSimBroker` protocol | 1–2 |
| SIMULATE hard-lock | 1 |
| US code map | 2 (`to_futu_code`) |
| Aggressive limit + 30s poll | 2 |
| No TradingCosts on fills | 2 (raw avg) |
| `broker: futu_sim` deploy, no broker.json | 3 |
| acc_id + capital/empty gate | 3 |
| tick selects broker | 4 |
| redo gate (no auto reverse) | 4 |
| CLI | 5 |
| Docs / VISION | 6 |
| Optional integration | 7 |
| No REAL / no advance change | Global + Task 1 |

No TBD placeholders. Types: `FutuTradeSession` Protocol, `OpenDTradeSession` concrete, `FutuSimBroker(session, *, acc_id: int)`.
