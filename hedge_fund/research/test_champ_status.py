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
    mandate.write_text(
        """
name: sim-1m
strategies:
  - name: sleeve
    blend: {mode: long_only, top_k: 10}
    models:
      - name: residual_momentum
        params: {lookback_days: 120, tilt: 1.0, scale: 0.25, halflife_days: 80}
rebalance: monthly
benchmark: SPY
"""
    )
    status = read_champ_status(state_path=state, mandate_path=mandate)
    assert status.decision and "Flip" in status.decision
    assert status.mandate_exists is True
    assert status.mandate_params["top_k"] == 10
    assert status.mandate_params["halflife_days"] == 80
    assert status.mandate_params["scale"] == 0.25
    text = format_champ_status(status, mandate)
    assert "238.2%" in text
    assert "never deploys" in text
    assert "top_k=10" in text
    assert "halflife_days=80" in text


def test_read_champ_status_lists_dual_sleeves(tmp_path: Path):
    state = tmp_path / "state.md"
    state.write_text(
        """## last_accepted
| Field | Value |
|-------|-------|
| Decision | **Flip champion** |
| Fund return | **+282.4%** |
| Walk-forward | **5/5** |
| Mandate | `sim-1m.yaml` |
"""
    )
    mandate = tmp_path / "sim-1m.yaml"
    mandate.write_text(
        """
name: sim-1m
strategies:
  - name: residmom-sleeve
    blend: {mode: long_only, top_k: 10}
    weight: 0.6
    models:
      - name: residual_momentum
        params: {lookback_days: 120, tilt: 1.0, scale: 0.30, halflife_days: 100}
  - name: absmom-sleeve
    blend: {mode: long_only, top_k: 10}
    weight: 0.4
    models:
      - name: momentum
        params: {lookback_days: 120, tilt: 1.0, halflife_days: 100}
rebalance: monthly
benchmark: SPY
"""
    )
    status = read_champ_status(state_path=state, mandate_path=mandate)
    assert status.mandate_params["n_sleeves"] == 2
    assert status.mandate_params["sleeves"][1]["model"] == "momentum"
    text = format_champ_status(status, mandate)
    assert "n_sleeves=2" in text
    assert "sleeve[1]:" in text
    assert "sleeve[2]:" in text
    assert "absmom-sleeve" in text
