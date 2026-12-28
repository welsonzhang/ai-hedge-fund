"""Champion status reader for RSI memory."""

from pathlib import Path

from hedge_fund.research.champ_status import format_champ_status, read_champ_status


def test_read_champ_status_from_state(tmp_path: Path):
    state = tmp_path / "state.md"
    state.write_text(
        """## last_accepted
| Field | Value |
|-------|-------|
| Decision | **Flip champion** |
| Fund return | **+238.2%** |
| Sharpe / Max DD | **1.16** / **25.4%** |
| Walk-forward | **5/5** |
| CPCV OOS beat-SPY | **10/10** |
| Mandate | `sim-1m.yaml` |
| Artifact | `~/x.json` |
"""
    )
    mandate = tmp_path / "sim-1m.yaml"
    mandate.write_text("name: sim-1m\n")
    status = read_champ_status(state_path=state, mandate_path=mandate)
    assert status.decision and "Flip" in status.decision
    assert status.mandate_exists is True
    text = format_champ_status(status, mandate)
    assert "238.2%" in text
    assert "never deploys" in text
