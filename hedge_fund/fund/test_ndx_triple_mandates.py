from pathlib import Path

from hedge_fund.fund.spec import load_spec

_REPO = Path(__file__).resolve().parents[2]
_Q05 = _REPO / "docs/rsi/mandates/sim-1m-triple-ndx-q05.yaml"
_Q10 = _REPO / "docs/rsi/mandates/sim-1m-triple-ndx-q10.yaml"


def test_triple_ndx_q05_loads():
    spec = load_spec(_Q05)
    assert spec.name == "sim-1m-triple-ndx-q05"
    assert spec.rebalance == "monthly"
    assert len(spec.strategies) == 3
    weights = {s.name: s.weight for s in spec.strategies}
    assert weights["residmom-sleeve"] == 0.5415
    assert weights["statarb-sleeve"] == 0.4085
    assert weights["quality-sleeve"] == 0.05
    assert abs(sum(weights.values()) - 1.0) < 1e-9
    q = next(s for s in spec.strategies if s.name == "quality-sleeve")
    assert q.models[0].name == "quality_hold"
    assert q.models[0].params.get("top_n") == 10


def test_triple_ndx_q10_loads():
    spec = load_spec(_Q10)
    assert spec.name == "sim-1m-triple-ndx-q10"
    weights = {s.name: s.weight for s in spec.strategies}
    assert weights["residmom-sleeve"] == 0.513
    assert weights["statarb-sleeve"] == 0.387
    assert weights["quality-sleeve"] == 0.10