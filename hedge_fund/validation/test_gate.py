"""Validation gate integration on synthetic curves."""

from hedge_fund.validation.gate import TrialCurve, run_validation_gate


def _nav_from_returns(rets, capital=100.0):
    nav = [capital]
    for r in rets:
        nav.append(nav[-1] * (1 + r))
    return nav


def test_gate_prefers_consistent_winner():
    # Champion steadily beats bench; decoy is noisy high-Sharpe IS pretender.
    n = 100
    bench_r = [0.001] * n
    good_r = [0.0015] * n
    bad_r = [0.005 if i % 10 == 0 else -0.001 for i in range(n)]
    bench = _nav_from_returns(bench_r)
    good = _nav_from_returns(good_r)
    bad = _nav_from_returns(bad_r)
    report = run_validation_gate(
        [
            TrialCurve("good", good, bench),
            TrialCurve("bad", bad, bench),
        ],
        champion="good",
        n_groups=5,
        n_test_groups=2,
        purge=0,
        embargo=0,
    )
    assert report.n_paths == 10
    assert 0.0 <= report.pbo <= 1.0
    assert report.champion_oos_beat_rate == 1.0
    assert report.champion_oos_excess_median > 0
