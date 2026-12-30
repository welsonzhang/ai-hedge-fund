from __future__ import annotations

import os
import sys
import types

import pandas as pd
import pytest

from hedge_fund.brokers.futu_sim import FutuSimBroker, OpenDTradeSession
from hedge_fund.brokers.models import Order


@pytest.fixture
def fake_futu(monkeypatch):
    """OpenDTradeSession imports futu lazily; unit tests must not need the SDK."""
    futu = types.ModuleType("futu")
    futu.TrdEnv = types.SimpleNamespace(SIMULATE="SIMULATE", REAL="REAL")
    futu.Currency = types.SimpleNamespace(USD="USD")
    futu.RET_OK = 0
    futu.TrdSide = types.SimpleNamespace(BUY="BUY", SELL="SELL")
    futu.OrderType = types.SimpleNamespace(NORMAL="NORMAL")
    monkeypatch.setitem(sys.modules, "futu", futu)
    return futu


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


def test_limit_price_buy_100_rounds_to_100_50():
    from hedge_fund.brokers.futu_sim import limit_price
    assert limit_price("buy", 100.0) == 100.50


def test_limit_price_sell_100_rounds_to_99_50():
    from hedge_fund.brokers.futu_sim import limit_price
    assert limit_price("sell", 100.0) == 99.50


def test_limit_price_buy_rounds_up_to_penny():
    from hedge_fund.brokers.futu_sim import limit_price
    # 33.33 * 1.005 = 33.49665; aggressive buy must land on a valid US penny.
    assert limit_price("buy", 33.33) == 33.50


def test_limit_price_sell_rounds_down_to_penny():
    from hedge_fund.brokers.futu_sim import limit_price
    # 33.33 * 0.995 = 33.16335; aggressive sell must land on a valid US penny.
    assert limit_price("sell", 33.33) == 33.16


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
    assert price == 100.50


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


def _opend_session(ctx, fake_futu):
    return OpenDTradeSession(ctx, trd_env=fake_futu.TrdEnv.SIMULATE)


class FakeAccinfoCtx:
    def __init__(self, frame: pd.DataFrame):
        self.frame = frame
        self.queries = []

    def accinfo_query(self, **kwargs):
        self.queries.append(kwargs)
        return 0, self.frame

    def close(self):
        pass


def test_cash_prefers_us_cash_over_hkd_cash_column(fake_futu):
    frame = pd.DataFrame([{"cash": 780_000.0, "us_cash": 100_000.0}])
    ctx = FakeAccinfoCtx(frame)
    session = _opend_session(ctx, fake_futu)
    assert session.cash(1) == 100_000.0
    assert ctx.queries[0]["currency"] == fake_futu.Currency.USD


class FakePositionCtx:
    def __init__(self, frame: pd.DataFrame):
        self.frame = frame

    def position_list_query(self, **kwargs):
        return 0, self.frame

    def close(self):
        pass


def test_positions_store_short_qty_as_negative(fake_futu):
    frame = pd.DataFrame([
        {"code": "US.AAPL", "qty": 10, "position_side": "LONG"},
        {"code": "US.MSFT", "qty": 5, "position_side": "short"},
        {"code": "US.TSLA", "qty": 3},
    ])
    session = _opend_session(FakePositionCtx(frame), fake_futu)
    assert session.positions(1) == {"AAPL": 10, "MSFT": -5, "TSLA": 3}


class FakePlaceCtx:
    def __init__(self):
        self.calls = []

    def place_order(self, **kwargs):
        self.calls.append(kwargs)
        return 0, pd.DataFrame([{"order_id": "oid-9"}])

    def close(self):
        pass


def test_place_limit_allows_fill_outside_rth(fake_futu):
    ctx = FakePlaceCtx()
    session = _opend_session(ctx, fake_futu)
    assert session.place_limit(code="US.AAPL", side="buy", qty=1, price=100.5, acc_id=7) == "oid-9"
    assert ctx.calls[0]["fill_outside_rth"] is True


class FakeOrderCtx:
    def __init__(self, frames):
        self.frames = list(frames)
        self.i = 0

    def order_list_query(self, **kwargs):
        frame = self.frames[min(self.i, len(self.frames) - 1)]
        self.i += 1
        return 0, frame

    def close(self):
        pass


def _order_frame(**fields):
    row = {"order_status": "SUBMITTED", "dealt_qty": 0, "qty": 10, "dealt_avg_price": 0}
    row.update(fields)
    return pd.DataFrame([row])


def test_wait_filled_succeeds_only_on_filled_all(monkeypatch, fake_futu):
    monkeypatch.setattr("hedge_fund.brokers.futu_sim.time.sleep", lambda _s: None)
    ctx = FakeOrderCtx([
        _order_frame(order_status="FILLED_PART", dealt_qty=4, dealt_avg_price=100.0),
        _order_frame(order_status="FILLED_ALL", dealt_qty=10, dealt_avg_price=100.25),
    ])
    session = _opend_session(ctx, fake_futu)
    assert session.wait_filled("oid-1", acc_id=1, timeout_s=1.0) == (100.25, 10)


def test_wait_filled_accepts_normalized_filled_all_enum_string(monkeypatch, fake_futu):
    monkeypatch.setattr("hedge_fund.brokers.futu_sim.time.sleep", lambda _s: None)
    ctx = FakeOrderCtx([
        _order_frame(order_status="OrderStatus.FILLED_ALL", dealt_qty=10, dealt_avg_price=99.5),
    ])
    session = _opend_session(ctx, fake_futu)
    assert session.wait_filled("oid-1", acc_id=1, timeout_s=1.0) == (99.5, 10)


@pytest.mark.parametrize("status", [
    "CANCELLED_PART", "FILL_CANCELLED", "CANCELLED_ALL", "FAILED", "DISABLED", "DELETED",
])
def test_wait_filled_raises_immediately_on_terminal_status(monkeypatch, fake_futu, status):
    monkeypatch.setattr("hedge_fund.brokers.futu_sim.time.sleep", lambda _s: None)
    ctx = FakeOrderCtx([
        _order_frame(order_status=status, dealt_qty=10, qty=10, dealt_avg_price=100.0),
    ])
    session = _opend_session(ctx, fake_futu)
    with pytest.raises(RuntimeError, match=status):
        session.wait_filled("oid-1", acc_id=1, timeout_s=1.0)
    assert ctx.i == 1


def test_wait_filled_does_not_treat_fill_cancelled_as_success(monkeypatch, fake_futu):
    monkeypatch.setattr("hedge_fund.brokers.futu_sim.time.sleep", lambda _s: None)
    ctx = FakeOrderCtx([
        _order_frame(order_status="FILL_CANCELLED", dealt_qty=10, qty=10, dealt_avg_price=100.0),
    ])
    session = _opend_session(ctx, fake_futu)
    with pytest.raises(RuntimeError, match="FILL_CANCELLED"):
        session.wait_filled("oid-1", acc_id=1, timeout_s=1.0)


@pytest.mark.skipif(
    os.environ.get("HEDGE_FUND_FUTU_SIM_LIVE") != "1" or not os.environ.get("FUTU_ACC_ID"),
    reason="set HEDGE_FUND_FUTU_SIM_LIVE=1 and FUTU_ACC_ID with OpenD + empty US sim account",
)
def test_live_sim_round_trip_tiny_order():
    acc_id = int(os.environ["FUTU_ACC_ID"])
    with OpenDTradeSession.connect() as session:
        broker = FutuSimBroker(session, acc_id=acc_id)
        before_cash = broker.cash()
        assert before_cash > 0
        _ = broker.positions()