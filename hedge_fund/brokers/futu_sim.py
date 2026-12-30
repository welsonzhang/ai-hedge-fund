"""FutuSimBroker — Broker backed by Futu OpenD TrdEnv.SIMULATE (US)."""

from __future__ import annotations

import math
import os
import time
from math import isfinite
from typing import Protocol

from hedge_fund.brokers.models import Fill, Order, Position

FUTU_HOST_ENV = "FUTU_OPEND_HOST"
FUTU_PORT_ENV = "FUTU_OPEND_PORT"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 11111
_KNOWN_PREFIXES = frozenset({
    "US", "HK", "SH", "SZ", "BJ", "SG", "JP", "KR", "AU", "CA", "BMS", "FX", "GI", "CC",
})

FILL_TIMEOUT_S = 30.0
FILL_POLL_S = 0.5
BUY_SLIP_MULT = 1.005
SELL_SLIP_MULT = 0.995
MIN_TICK = 0.01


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


def _ceil_penny(price: float) -> float:
    return math.ceil(price * 100.0 - 1e-9) / 100.0


def _floor_penny(price: float) -> float:
    return math.floor(price * 100.0 + 1e-9) / 100.0


def limit_price(side: str, ref: float) -> float:
    if side == "buy":
        return _ceil_penny(max(ref * BUY_SLIP_MULT, ref + MIN_TICK))
    return _floor_penny(min(ref * SELL_SLIP_MULT, ref - MIN_TICK))


def _usd_cash_from_accinfo(data) -> float:
    row = data.iloc[0]
    for key in ("us_cash", "usd_cash", "cash", "avl_withdrawal_cash"):
        if key in data.columns:
            return float(row[key])
    raise RuntimeError(f"accinfo_query: no cash column in {list(data.columns)}")


def _signed_position_qty(qty, position_side) -> int:
    shares = int(qty)
    if str(position_side or "").strip().upper() == "SHORT":
        return -abs(shares)
    return shares


_TERMINAL_ORDER_STATUSES = frozenset({
    "CANCELLED_PART", "FILL_CANCELLED", "CANCELLED_ALL", "FAILED", "DISABLED", "DELETED",
})


def _normalize_order_status(status) -> str:
    text = str(status or "").strip().upper()
    if "." in text:
        text = text.rsplit(".", 1)[-1]
    return text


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
        if str(trd_env).upper() != "SIMULATE":
            raise ValueError("FutuSimBroker only supports TrdEnv.SIMULATE")
        from futu import OpenSecTradeContext, TrdEnv, TrdMarket
        host = host or os.environ.get(FUTU_HOST_ENV, DEFAULT_HOST)
        port = port if port is not None else int(os.environ.get(FUTU_PORT_ENV, DEFAULT_PORT))
        ctx = OpenSecTradeContext(host=host, port=port, filter_trdmarket=TrdMarket.US)
        return cls(ctx, trd_env=TrdEnv.SIMULATE)

    def cash(self, acc_id: int) -> float:
        from futu import RET_OK, Currency
        ret, data = self._ctx.accinfo_query(
            trd_env=self._trd_env, acc_id=acc_id, refresh_cache=True,
            currency=Currency.USD,
        )
        if ret != RET_OK:
            raise RuntimeError(f"accinfo_query failed: {data}")
        return _usd_cash_from_accinfo(data)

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
            side = row["position_side"] if "position_side" in data.columns else None
            qty = _signed_position_qty(row["qty"], side)
            if qty != 0:
                out[ticker] = qty
        return out

    def place_limit(self, *, code: str, side: str, qty: int, price: float, acc_id: int) -> str:
        from futu import RET_OK, TrdSide, OrderType
        trd_side = TrdSide.BUY if side == "buy" else TrdSide.SELL
        ret, data = self._ctx.place_order(
            price=float(price), qty=int(qty), code=code, trd_side=trd_side,
            order_type=OrderType.NORMAL, trd_env=self._trd_env, acc_id=acc_id,
            fill_outside_rth=True,  # SIMULATE paper ticks often run after the US cash session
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
            status = _normalize_order_status(row.get("order_status", row.get("status", "")))
            dealt_qty = int(float(row.get("dealt_qty", 0) or 0))
            qty = int(float(row.get("qty", 0) or 0))
            avg = float(row.get("dealt_avg_price", 0) or 0)
            if status == "FILLED_ALL" and dealt_qty == qty and qty > 0:
                return avg, dealt_qty
            if status in _TERMINAL_ORDER_STATUSES:
                raise RuntimeError(f"order {order_id} ended with status {status}")
            # SUBMITTED / WAITING_SUBMIT / FILLED_PART keep polling until timeout.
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