from datetime import date, timedelta
import json

import numpy as np
import pytest

from work.crypto.baselines import (
    baseline_returns,
    block_bootstrap_sharpe,
    buy_and_hold_returns,
    cash_returns,
    compare_to_baselines,
    deflated_sharpe_ratio,
    equal_weight_returns,
    expected_max_sharpe,
    fold_baseline_results,
    momentum_returns,
    probabilistic_sharpe_ratio,
)
from work.crypto.research_utils import performance_metrics, top1_long_returns


def test_cash_is_flat():
    assert np.all(cash_returns(5) == 0.0)


def test_equal_weight_matches_row_mean():
    realized = np.array([[0.01, 0.03], [-0.02, 0.02]])
    np.testing.assert_allclose(equal_weight_returns(realized), [0.02, 0.0])


def test_buy_and_hold_weights_drift_vs_rebalanced():
    realized = np.array([[0.5, -0.1], [0.5, -0.1], [0.5, -0.1]])
    bah = buy_and_hold_returns(realized)
    ew = equal_weight_returns(realized)
    # after the winner grows, buy&hold tilts toward it -> diverges from equal weight
    assert bah[0] == ew[0]
    assert bah[-1] > ew[-1]


def test_momentum_has_no_lookahead_and_matches_length():
    rng = np.random.default_rng(0)
    realized = rng.normal(0, 0.02, size=(80, 4))
    out = momentum_returns(realized, lookback=10)
    assert out.shape == (80,)
    # first `lookback` rows have no history -> cash -> zero return
    assert np.allclose(out[:10], 0.0)


def test_baseline_returns_keys():
    realized = np.random.default_rng(1).normal(0, 0.02, size=(60, 3))
    series = baseline_returns(realized, momentum_lookback=15)
    assert set(series) == {"cash", "equal_weight", "buy_and_hold", "momentum"}
    assert all(v.shape == (60,) for v in series.values())


def test_block_bootstrap_ci_ordered_and_prob_bounded():
    returns = np.random.default_rng(2).normal(0.001, 0.02, size=300)
    res = block_bootstrap_sharpe(returns, block_size=20, n_boot=500, seed=3)
    assert res["ci_low"] <= res["sharpe_bootstrap_mean"] <= res["ci_high"]
    assert 0.0 <= res["prob_sharpe_gt_0"] <= 1.0


def test_psr_higher_for_stronger_track_record():
    weak = np.random.default_rng(4).normal(0.0002, 0.02, size=300)
    strong = np.random.default_rng(4).normal(0.003, 0.02, size=300)
    assert probabilistic_sharpe_ratio(strong)["psr"] > probabilistic_sharpe_ratio(weak)["psr"]


def test_expected_max_sharpe_grows_with_trials():
    assert expected_max_sharpe(0.25, 1) == 0.0
    assert expected_max_sharpe(0.25, 50) > expected_max_sharpe(0.25, 5) > 0.0


def test_dsr_below_psr_when_many_trials():
    returns = np.random.default_rng(5).normal(0.002, 0.02, size=400)
    psr = probabilistic_sharpe_ratio(returns)["psr"]
    dsr = deflated_sharpe_ratio(returns, variance_of_trial_sharpes=0.25, n_trials=50)["dsr"]
    assert dsr < psr


def test_compare_to_baselines_structure():
    rng = np.random.default_rng(6)
    realized = rng.normal(0, 0.02, size=(120, 4))
    strategy = realized[:, 0] * 0.5  # arbitrary strategy series
    report = compare_to_baselines(strategy, realized, momentum_lookback=20, n_boot=300)
    assert set(report["strategy_beats_baseline"]) == {"cash", "equal_weight", "buy_and_hold", "momentum"}
    for name in ("strategy", "cash", "equal_weight", "buy_and_hold", "momentum"):
        assert "metrics" in report[name] and "bootstrap" in report[name]


def test_baselines_without_costs_are_gross():
    realized = np.random.default_rng(7).normal(0, 0.02, size=(50, 3))
    np.testing.assert_allclose(equal_weight_returns(realized), realized.mean(axis=1))
    np.testing.assert_allclose(
        equal_weight_returns(realized, np.zeros(3)), equal_weight_returns(realized)
    )


def test_passive_baselines_pay_the_asset_costs():
    realized = np.array([[0.10, 0.0], [0.0, 0.0]])
    costs = np.array([0.01, 0.02])
    # entry: half the capital in each asset
    entry = 0.5 * 0.01 + 0.5 * 0.02
    np.testing.assert_allclose(buy_and_hold_returns(realized, costs), [0.05 - entry, 0.0])
    # day 2: weights drifted to 0.55/1.05 and 0.50/1.05 and are traded back to 0.5
    drift = 0.55 / 1.05 - 0.5
    np.testing.assert_allclose(
        equal_weight_returns(realized, costs), [0.05 - entry, -drift * (0.01 + 0.02)]
    )
    with pytest.raises(ValueError):
        equal_weight_returns(realized, np.array([0.01]))


def test_momentum_history_warms_up_without_lookahead():
    full = np.random.default_rng(8).normal(0.002, 0.02, size=(60, 3))
    costs = np.array([0.001, 0.002, 0.003])
    warm = momentum_returns(full[20:], 20, costs, history=full[:20])
    # same trades as running on the whole sample, which is in cash for 20 days
    np.testing.assert_allclose(warm, momentum_returns(full, 20, costs)[20:])
    changed = full.copy()
    changed[50:] = 0.5
    np.testing.assert_allclose(
        momentum_returns(changed[20:], 20, costs, history=full[:20])[:30], warm[:30]
    )


def test_compare_rejects_misaligned_strategy():
    realized = np.random.default_rng(9).normal(0, 0.02, size=(60, 3))
    with pytest.raises(ValueError):
        compare_to_baselines(realized[1:, 0], realized, n_boot=10)


def test_fold_results_share_matrix_costs_and_dates_with_strategy():
    rng = np.random.default_rng(10)
    labels = rng.normal(0.001, 0.02, size=(100, 3))
    dates = [date(2025, 1, 1) + timedelta(days=i) for i in range(100)]
    costs = np.array([0.001, 0.002, 0.003])
    realized = labels[60:98].astype(np.float32)
    strategy, _ = top1_long_returns(rng.normal(size=realized.shape), realized, one_way_costs=costs)

    fold = fold_baseline_results(strategy, realized, costs, labels, dates, first_row=60, seed=1)
    json.dumps(fold, allow_nan=False)

    series = fold["out_of_sample_returns"]
    assert series["dates"][0] == dates[60].isoformat()
    assert {len(values) for values in series.values()} == {38}
    np.testing.assert_allclose(series["equal_weight"], equal_weight_returns(realized, costs))
    np.testing.assert_allclose(
        series["momentum"], momentum_returns(realized, 30, costs, labels[30:60])
    )
    report = fold["baseline_comparison"]
    for name in ("strategy", "equal_weight", "buy_and_hold", "momentum"):
        expected = performance_metrics(np.asarray(series[name]))["sharpe"]
        assert report[name]["metrics"]["sharpe"] == pytest.approx(expected)


def test_fold_results_accept_windows_shorter_than_the_bootstrap_block():
    labels = np.random.default_rng(11).normal(0, 0.02, size=(12, 2))
    dates = [date(2025, 1, 1) + timedelta(days=i) for i in range(12)]
    fold = fold_baseline_results(labels[2:, 0], labels[2:], np.zeros(2), labels, dates, 2, seed=0)
    assert fold["baseline_comparison"]["strategy"]["bootstrap"]["block_size"] == 10
