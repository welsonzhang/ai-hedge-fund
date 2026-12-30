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