"""X7 예산 넘김: τ 는 val 에서만 정하고 확신도가 낮은 test 행만 넘긴다."""
import numpy as np

from src.eval.relabel_eval import budget_route


def test_budget_route_uses_val_threshold_and_lowest_confidence():
    solo = {"y": np.zeros(10, int)}
    val = np.linspace(0.6, 1.0, 101)
    for k in range(1, 6):
        solo[f"val_probs_{k}"] = np.stack([val, 1 - val], 1)
        solo[f"test_idx_{k}"] = np.array([2 * k - 2, 2 * k - 1])
        solo[f"test_probs_{k}"] = np.array([[0.61, 0.39], [0.99, 0.01]])   # τ(5%)=0.62
    assert budget_route(solo, 0.05).tolist() == [True, False] * 5
