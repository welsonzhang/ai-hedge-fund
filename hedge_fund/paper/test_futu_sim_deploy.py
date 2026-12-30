import yaml
import pytest
from hedge_fund.backtesting.test_fund import FakeAnalyst
from hedge_fund.fund import FundSpec
from hedge_fund.paper.deployed import deploy, load_deployed, BROKER_FILE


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
