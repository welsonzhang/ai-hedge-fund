"""Tests for research scoreboard ranking."""

import json
from pathlib import Path

from hedge_fund.research.scoreboard import format_scoreboard, load_scoreboard, scoreboard_dict


def test_load_scoreboard_ranks_by_fund(tmp_path: Path):
    a = tmp_path / "dual-absmom-static-5y-20261228-181353.json"
    b = tmp_path / "monthly-lb252-tilt10-5y-20261228-181705.json"
    a.write_text(json.dumps({"fund": 2.376, "champ": 2.382, "sharpe": 1.22, "max_dd": 0.246, "wf": "5/5", "flip": False}))
    b.write_text(json.dumps({"fund": 2.099, "champ": 2.382, "sharpe": 1.07, "max_dd": 0.284, "wf": "4/5", "flip": False}))
    (tmp_path / "noise.json").write_text("{}")
    rows = load_scoreboard(tmp_path, limit=10)
    assert [r.name for r in rows] == ["dual-absmom-static", "monthly-lb252-tilt10"]
    assert rows[0].fund == 2.376
    assert rows[0].flip is False


def test_load_scoreboard_reads_verify_cli_schema(tmp_path: Path):
    path = tmp_path / "ewm100s30-tilt08-5y-20261228-183438.json"
    path.write_text(
        json.dumps(
            {
                "challenger_return": 2.476,
                "incumbent_return": 2.816,
                "challenger_sharpe": 1.17,
                "challenger_max_dd": 0.27,
                "challenger_wf_beat": 5,
                "challenger_wf_years": 5,
                "promote": False,
            }
        )
    )
    rows = load_scoreboard(tmp_path, limit=5)
    assert len(rows) == 1
    assert rows[0].name == "ewm100s30-tilt08"
    assert rows[0].fund == 2.476
    assert rows[0].champ == 2.816
    assert rows[0].wf == "5/5"
    assert rows[0].flip is False


def test_format_scoreboard_includes_gap():
    from hedge_fund.research.scoreboard import ScoreboardRow

    rows = [
        ScoreboardRow(
            name="x",
            fund=2.376,
            champ=2.382,
            sharpe=1.22,
            max_dd=0.246,
            wf="5/5",
            flip=False,
            path="/tmp/x.json",
        )
    ]
    text = format_scoreboard(rows, champ_hint=2.382)
    assert "gap=-0.6%" in text or "gap=-0.60%" in text or "gap=-0.6" in text
    assert scoreboard_dict(rows)["n"] == 1
