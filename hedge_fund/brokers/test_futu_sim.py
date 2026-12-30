from __future__ import annotations

import os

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


@pytest.mark.skipif(
    os.environ.get("HEDGE_FUND_FUTU_SIM_LIVE") != "1",
    reason="set HEDGE_FUND_FUTU_SIM_LIVE=1 with OpenD + empty US sim account",
)
def test_live_sim_round_trip_tiny_order():
    acc_id = int(os.environ["FUTU_ACC_ID"])
    with OpenDTradeSession.connect() as session:
        broker = FutuSimBroker(session, acc_id=acc_id)
        before_cash = broker.cash()
        assert before_cash > 0
        _ = broker.positions()