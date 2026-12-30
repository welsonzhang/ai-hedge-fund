"""A deployed fund: a mandate pointed at a universe, with a home on disk.

A mandate is the desk and names no tickers. Deploying it fixes the universe
and gives it a directory that the ledger, the broker's book and the kill
switch live in. The mandate is snapshotted into fund.yaml: a paper fund's
rules must not drift under it between ticks, and `execute_decision` refuses
to execute a decision made under a different spec.
"""

from __future__ import annotations

import re
from datetime import date as _date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError

from hedge_fund.brokers.paper import PaperBroker
from hedge_fund.fund import FundSpec, normalize_universe
from hedge_fund.paper.ledger import Ledger
from hedge_fund.paths import PAPER_DIR

FUND_FILE = "fund.yaml"
BROKER_FILE = "broker.json"

_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


class DeployedFund(BaseModel):
    """What fund.yaml holds."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[2] = 2
    name: str
    spec: FundSpec                      # snapshot of the mandate at deploy time
    universe: list[str]
    broker: Literal["paper", "futu_sim"] = "paper"
    acc_id: int | None = None
    created: str                        # YYYY-MM-DD


def validate_fund_name(name: str) -> str:
    """A fund name is a directory name: no separators, nothing hidden."""
    if not _NAME.fullmatch(name) or name in (".", ".."):
        raise ValueError(
            f"invalid fund name {name!r}: use letters, digits, '.', '_' or '-', "
            "starting with a letter or digit"
        )
    return name


def deploy(
    name: str, spec: FundSpec, universe: list[str], *, root: Path = PAPER_DIR,
    broker: Literal["paper", "futu_sim"] = "paper",
    acc_id: int | None = None,
    trade_session=None,
) -> Path:
    """Create paper/<name>/ with an empty ledger and a book seeded with the
    mandate's capital. Returns the fund's directory. Refuses to overwrite.

    ``futu_sim`` funds persist ``acc_id`` in fund.yaml and do not write
    broker.json; the sim account must be empty with cash equal to capital.
    """
    validate_fund_name(name)
    universe = normalize_universe(universe)
    directory = Path(root) / name
    if directory.exists():
        raise FileExistsError(f"paper fund {name!r} already exists at {directory}")
    if broker not in ("paper", "futu_sim"):
        raise ValueError(f"unknown broker {broker!r}")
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
        (directory / FUND_FILE).write_text(
            yaml.safe_dump(deployed.model_dump(), sort_keys=False)
        )
        Ledger(directory).init()
        return directory

    deployed = DeployedFund(
        name=name, spec=spec, universe=universe, created=_date.today().isoformat(),
    )
    directory.mkdir(parents=True)
    (directory / FUND_FILE).write_text(
        yaml.safe_dump(deployed.model_dump(), sort_keys=False)
    )
    PaperBroker.create(directory / BROKER_FILE, spec.capital, spec.costs)
    Ledger(directory).init()
    return directory


def load_deployed(directory: str | Path) -> DeployedFund:
    """Read paper/<name>/fund.yaml, raising ValueError with the path on any problem."""
    path = Path(directory) / FUND_FILE
    try:
        data = yaml.safe_load(path.read_text())
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise ValueError(f"{path}: cannot read the deployed fund: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path}: the deployed fund must be a YAML mapping")
    try:
        return DeployedFund.model_validate(data)
    except ValidationError as exc:
        errors = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
        raise ValueError(f"{path}: {errors}") from exc


def list_deployed(root: Path = PAPER_DIR) -> list[Path]:
    """Every fund directory under *root*, in name order."""
    root = Path(root)
    if not root.exists():
        return []
    return sorted(p for p in root.iterdir() if (p / FUND_FILE).is_file())
