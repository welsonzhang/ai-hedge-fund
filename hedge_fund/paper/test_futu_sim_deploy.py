from datetime import datetime

import yaml
import pytest
from hedge_fund.backtesting.test_fund import FakeAnalyst, FakeDataClient, SERIES
from hedge_fund.data import sessions
from hedge_fund.fund import Fund, FundSpec
from hedge_fund.paper.deployed import deploy, load_deployed, BROKER_FILE
from hedge_fund.paper.ledger import Ledger
from hedge_fund.paper.tick import redo, tick


@pytest.fixture(autouse=True)
def registered_fakes(monkeypatch):
    from hedge_fund.signals import ALPHA_MODEL_REGISTRY
    monkeypatch.setitem(ALPHA_MODEL_REGISTRY, "a", FakeAnalyst)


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
        self.closed = False
    def cash(self, acc_id): return self._cash
    def positions(self, acc_id): return dict(self._shares)
    def close(self):
        self.closed = True


@pytest.fixture
def clock(monkeypatch):
    def set_today(day: str, hour: int = 12):
        y, m, d = map(int, day.split("-"))
        class Clock:
            @staticmethod
            def now(tz):
                return datetime(y, m, d, hour, tzinfo=tz)
        monkeypatch.setattr(sessions, "datetime", Clock)
    return set_today


def _build_fund(spec):
    return Fund(spec, models={"solo": [FakeAnalyst("a", {"AAPL": 1})]})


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


def test_open_broker_futu_sim_uses_session(tmp_path):
    import importlib
    from hedge_fund.brokers.futu_sim import FutuSimBroker
    tick_mod = importlib.import_module("hedge_fund.paper.tick")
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
    deploy(
        "f2", _spec(), ["AAPL"], root=tmp_path,
        broker="futu_sim", acc_id=7, trade_session=GateSession(cash=100_000.0),
    )
    from hedge_fund.paper.tick import _assert_futu_matches
    with pytest.raises(ValueError, match="redo"):
        _assert_futu_matches(
            session, acc_id=7, cash=100_000.0, positions={},
        )


def test_assert_futu_matches_when_book_agrees():
    from hedge_fund.paper.tick import _assert_futu_matches
    session = GateSession(cash=100_000.0, shares={"AAPL": 3})
    _assert_futu_matches(
        session, acc_id=7, cash=100_000.0, positions={"AAPL": 3},
    )


def test_redo_futu_sim_refuses_before_rewind_when_book_drifted(tmp_path, clock):
    clock("2024-06-04")
    empty = GateSession(cash=100_000.0)
    directory = deploy(
        "f-redo", _spec(), ["AAPL"], root=tmp_path,
        broker="futu_sim", acc_id=7, trade_session=empty,
    )
    first = tick(
        directory, FakeDataClient(SERIES), build_fund=_build_fund, trade_session=empty,
    )
    ledger = Ledger(directory)
    assert ledger.sessions() == [first.session]
    assert empty.closed is False

    drifted = GateSession(cash=100_000.0, shares={"AAPL": 3})
    with pytest.raises(ValueError, match="redo"):
        redo(
            directory, FakeDataClient(SERIES),
            build_fund=_build_fund, trade_session=drifted,
        )
    assert ledger.latest() == first
    assert ledger.sessions() == [first.session]
    assert not (directory / "ledger" / "superseded").exists()
    assert drifted.closed is False


def test_redo_futu_sim_rewinds_when_book_matches(tmp_path, clock):
    clock("2024-06-04")
    empty = GateSession(cash=100_000.0)
    directory = deploy(
        "f-match", _spec(), ["AAPL"], root=tmp_path,
        broker="futu_sim", acc_id=7, trade_session=empty,
    )
    first = tick(
        directory, FakeDataClient(SERIES), build_fund=_build_fund, trade_session=empty,
    )
    matching = GateSession(cash=100_000.0)
    again = redo(
        directory, FakeDataClient(SERIES),
        build_fund=_build_fund, trade_session=matching,
    )
    ledger = Ledger(directory)
    assert again.session == first.session
    assert ledger.sessions() == [first.session]
    kept = list((directory / "ledger" / "superseded").glob("*.json"))
    assert len(kept) == 1
    assert matching.closed is False


def test_run_closes_owned_opend_session(tmp_path, clock, monkeypatch):
    clock("2024-06-04")
    owned = GateSession(cash=100_000.0)
    monkeypatch.setattr(
        "hedge_fund.brokers.futu_sim.OpenDTradeSession.connect",
        classmethod(lambda cls: owned),
    )
    directory = deploy(
        "f-own", _spec(), ["AAPL"], root=tmp_path,
        broker="futu_sim", acc_id=7, trade_session=GateSession(cash=100_000.0),
    )
    tick(directory, FakeDataClient(SERIES), build_fund=_build_fund)
    assert owned.closed is True
