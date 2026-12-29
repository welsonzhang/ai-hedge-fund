"""Promote-check dry-run never auto-approves paper deploy."""

from pathlib import Path

from hedge_fund.research.promote_check import format_promote_check, run_promote_check


def test_promote_check_blocks_auto_ready(tmp_path: Path):
    state = tmp_path / "state.md"
    state.write_text(
        """# RSI State
## last_accepted
| Field | Value |
|-------|-------|
| Decision | **Flip champion** |
| Fund return | **+238.2%** vs SPY **+98.1%** |
| Walk-forward | **5/5** |
| CPCV OOS beat-SPY | **10/10** · median excess **+33.3%** |
| Mandate | `sim-1m.yaml` |
"""
    )
    mandate = tmp_path / "sim-1m.yaml"
    mandate.write_text("name: sim-1m\nrebalance: monthly\nbenchmark: SPY\n")
    report = run_promote_check(state_path=state, mandate_path=mandate)
    assert report.ready is False
    assert all(i.ok for i in report.items if i.key != "human_approval_required" or True)
    assert "NOT READY" in format_promote_check(report)
    assert "never deploys" in format_promote_check(report).lower() or "human" in format_promote_check(report).lower()


def test_promote_check_flags_missing_mandate(tmp_path: Path):
    state = tmp_path / "state.md"
    state.write_text("## last_accepted\n| Field | Value |\n|-------|-------|\n| Decision | Flip |\n")
    report = run_promote_check(state_path=state, mandate_path=tmp_path / "missing.yaml")
    assert report.ready is False
    assert any(i.key == "mandate_path_exists" and not i.ok for i in report.items)
