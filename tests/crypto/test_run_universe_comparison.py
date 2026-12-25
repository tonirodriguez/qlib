import json

import numpy as np
import pytest

from work.crypto.baselines import deflated_sharpe_ratio
from work.crypto.evaluate_experiment_gates import evaluate_universe
from work.crypto.research_utils import performance_metrics
from work.crypto.run_universe_comparison import (
    PROJECT_ROOT,
    UNIVERSES,
    build_comparison,
    comparison_plan,
    parse_seeds,
    robustness_report,
)


def test_comparison_plan_uses_same_seeds_for_all_universes():
    plan = comparison_plan((42, 43))
    assert len(plan) == 6
    for universe in UNIVERSES:
        assert [item["seed"] for item in plan if item["universe"] == universe] == [42, 43]


def test_reduced_universe_removes_xlm_but_retains_xrp():
    reduced = UNIVERSES["reduced_8_no_xlm"]
    assert "XLM" not in reduced
    assert "XRP" in reduced
    assert parse_seeds("42, 43") == (42, 43)


def nested_report(universe, seed, with_series=True):
    rng = np.random.default_rng(seed + 100 * list(UNIVERSES).index(universe))
    folds = []
    for _ in range(3):
        returns = rng.normal(0.001, 0.02, size=90)
        metrics = performance_metrics(returns)
        fold = {
            "test_metrics": {"sharpe": metrics["sharpe"], "outperformance": 0.1},
            "calibrated_cost_metrics": metrics,
            "cost_scenarios": {"adverse": metrics},
        }
        if with_series:
            fold["out_of_sample_returns"] = {"strategy": returns.tolist()}
            fold["baseline_comparison"] = {
                "strategy_beats_baseline": {"cash": metrics["sharpe"] > 0, "momentum": False}
            }
        folds.append(fold)
    return {"comparison_universe": universe, "seed": seed, "folds": folds}


def test_robustness_counts_trials_and_uses_per_period_variance():
    reports = [nested_report(name, seed) for name in UNIVERSES for seed in (42, 43, 44)]
    result = robustness_report(reports)
    sharpes = [f["calibrated_cost_metrics"]["sharpe"] for r in reports for f in r["folds"]]
    assert result["n_trials"] == 9
    assert result["fold_sharpe_variance_annualized"] == pytest.approx(np.var(sharpes, ddof=1))
    assert result["fold_sharpe_variance_per_period"] == pytest.approx(np.var(sharpes, ddof=1) / 365)

    returns = np.concatenate([f["out_of_sample_returns"]["strategy"] for f in reports[0]["folds"]])
    expected = deflated_sharpe_ratio(returns, np.var(sharpes, ddof=1) / 365, 9)
    universe = result["universes"]["original_5"]
    assert universe["dsr_by_seed"]["42"] == pytest.approx(expected)
    values = [item["dsr"] for item in universe["dsr_by_seed"].values()]
    assert universe["dsr_min"] == min(values)
    assert universe["dsr_median"] == np.median(values)
    assert universe["baseline_fold_observations"] == 9
    assert universe["beats_baseline_fold_fraction"]["momentum"] == 0.0


def test_reports_without_fold_series_still_count_as_trials():
    old = nested_report("original_5", 42, with_series=False)
    new = nested_report("original_5", 43)
    result = robustness_report([old, new])
    universe = result["universes"]["original_5"]
    assert result["n_trials"] == 2
    assert universe["dsr_by_seed"]["42"] is None
    assert universe["dsr_median"] == universe["dsr_by_seed"]["43"]["dsr"]
    assert universe["baseline_fold_observations"] == 3


def test_existing_pilot_reports_rebuild_the_same_aggregate_and_gates():
    pilot = PROJECT_ROOT / "work/crypto/output/universe_comparison_pilot"
    if not (pilot / "comparison.json").exists():
        pytest.skip("pilot outputs not available")
    plan = comparison_plan((42, 43))
    reports = []
    for item in plan:
        path = pilot / f"{item['universe']}_seed_{item['seed']}" / "nested_results.json"
        reports.append({**json.loads(path.read_text()), "comparison_universe": item["universe"]})
    if any("out_of_sample_returns" in fold for report in reports for fold in report["folds"]):
        pytest.skip("pilot outputs were regenerated")
    rebuilt = build_comparison(plan, reports)
    published = json.loads((pilot / "comparison.json").read_text())
    for universe, metrics in published["aggregate"].items():
        actual = dict(rebuilt["aggregate"][universe])
        assert actual.pop("seeds") == metrics.pop("seeds")
        assert actual == pytest.approx(metrics)
    assert all(u["dsr_median"] is None for u in rebuilt["robustness"]["universes"].values())

    gates = json.loads((PROJECT_ROOT / "work/crypto/experiment_protocol.json").read_text())
    evaluated = json.loads((pilot / "gate_evaluation.json").read_text())["evaluations"]
    for universe, metrics in rebuilt["aggregate"].items():
        assert evaluate_universe(metrics, gates["predeclared_gates"]) == evaluated[universe]
