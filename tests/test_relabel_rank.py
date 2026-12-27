"""X4 판정: 뚜렷한 역전은 R1, 유의성만 사라지면 R2, 그대로면 '확인하지 못했다'."""
import numpy as np

from src.eval.relabel_rank import compare

NOISE = np.array([1, -1, 2, -2, 0]) * 1e-4


def test_verdicts_follow_prereg():
    high, low = 0.95 + NOISE, 0.90 - NOISE
    flipped = compare({"a": high, "b": low}, {"a": low, "b": high})
    assert flipped["r1"] == 1 and flipped["verdict"] == "모델 우열이 라벨에 따라 바뀐다"
    assert flipped["kendall_tau"] == -1

    faded = compare({"a": high, "b": low}, {"a": 0.951 + 100 * NOISE, "b": 0.95 + 0 * NOISE})
    assert (faded["r1"], faded["r2"]) == (0, 1) and faded["verdict"] == "우열의 확실함이 바뀐다"

    same = compare({"a": high, "b": low}, {"a": high, "b": low})
    assert (same["r1"], same["r2"]) == (0, 0) and "확인하지 못했다" in same["verdict"]
