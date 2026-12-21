"""X2 Confident Learning 구현 검증 — 가설의 두 경우(무작위 오류는 찾고, 외운 오류는 못 찾음)를 합성 데이터로 고정한다."""
import numpy as np

from src.eval.label_issue_cl import find_label_issues, random_flip, wilson


def _probs_from(true_class, n_classes, confidence, rng):
    """정답 클래스에 confidence, 나머지에 균등 — '모델이 진짜 클래스를 본다'는 상황."""
    probs = np.full((len(true_class), n_classes), (1 - confidence) / (n_classes - 1))
    probs[np.arange(len(true_class)), true_class] = confidence
    return probs + rng.uniform(0, 1e-3, probs.shape)          # 동률 깨기


def test_random_flips_are_found():
    rng = np.random.default_rng(0)
    truth = rng.integers(0, 3, 3000)
    noisy, flipped = random_flip(truth, np.ones(3000, bool), 300, 3, seed=1)
    assert np.all(noisy[flipped] != truth[flipped]) and np.all(noisy[~flipped] == truth[~flipped])
    found = find_label_issues(noisy, _probs_from(truth, 3, 0.9, rng))
    flags = found["prune_by_noise_rate"]
    assert flags[flipped].mean() > 0.9          # 뒤집힌 행 대부분 표시
    assert flags[~flipped].mean() < 0.02        # 깨끗한 행은 거의 표시 안 함


def test_memorized_labels_are_invisible():
    # 모델이 (틀린) 라벨 자체를 확신 있게 예측하면 CL 은 그 행을 오류로 볼 근거가 없다 — X2 가설의 기제.
    rng = np.random.default_rng(0)
    truth = rng.integers(0, 3, 3000)
    noisy, flipped = random_flip(truth, np.ones(3000, bool), 300, 3, seed=1)
    found = find_label_issues(noisy, _probs_from(noisy, 3, 0.95, rng))
    assert found["prune_by_noise_rate"][flipped].mean() == 0.0


def test_wilson_interval_bounds():
    low, high = wilson(50, 100)
    assert low < 0.5 < high and 0 <= low and high <= 1
    assert wilson(0, 0) is None
