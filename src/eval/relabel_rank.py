"""X4 — 같은 fold 에서 라벨만 바꾸면 모델 비교의 결론(순위·우열)이 바뀌는가.

원 라벨 실행과 보정 라벨 실행(`_rlpo`, fold 는 원 라벨로 배정)을 fold 별로 짝지어 비교한다.
규칙·판정 기준은 docs/paper_revision/03_prereg_v2.md §X4 에 보정 라벨 학습 전에 고정했다.
"""
from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import kendalltau

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.eval.cv_compare import holm_bonferroni  # noqa: E402
from src.eval.gate_confirm import corrected_t  # noqa: E402

RESULTS = PROJECT_ROOT / "experiments/results"
# 모델 → (원 라벨 tag, 보정 라벨 tag). 가중치 저장 실행은 산출물 이름만 다르고 학습 설정은 같다.
TAGS = {
    "tfidf_logreg": ("tfidf_logreg_raw_sealed", "tfidf_logreg_raw_rlpo_sealed"),
    "charcnn_tiny": ("charcnn_tiny_raw_sealed", "charcnn_tiny_raw_rlpo_sealed"),
    "charcnn": ("charcnn_raw_sealed", "charcnn_raw_rlpo_sealed_ckpt"),
    "charcnn_ee": ("charcnn_ee_raw_sealed", "charcnn_ee_raw_rlpo_sealed"),
    "bilstm": ("bilstm_raw_sealed", "bilstm_raw_rlpo_sealed"),
    "distilbert": ("distilbert_raw_lr2e-05_sealed", "distilbert_raw_lr2e-05_rlpo_sealed_ckpt"),
}


def test_pairs(diffs: list[np.ndarray]) -> list[float]:
    """쌍별 보정 t 의 Holm p. 분산이 0 이면 검정할 수 없으므로 p=1 로 두어 유의로 세지 않는다."""
    raw = [corrected_t(d)["p"] for d in diffs]
    return [float(p) for p in holm_bonferroni([1.0 if p is None else p for p in raw])]


def compare(original: dict[str, np.ndarray], corrected: dict[str, np.ndarray]) -> dict:
    """fold 별 점수(모델 → 5개) 두 벌로 prereg §X4 의 R1·R2·R3 를 판정한다."""
    pairs = list(combinations(original, 2))
    before = [original[a] - original[b] for a, b in pairs]
    after = [corrected[a] - corrected[b] for a, b in pairs]
    p_before, p_after = test_pairs(before), test_pairs(after)
    p_change = test_pairs([y - x for x, y in zip(before, after)])
    rows = []
    for i, (a, b) in enumerate(pairs):
        flipped = before[i].mean() * after[i].mean() < 0
        rows.append({"pair": f"{a} - {b}", "diff_original": float(before[i].mean()),
                     "diff_corrected": float(after[i].mean()), "p_original": p_before[i],
                     "p_corrected": p_after[i], "p_change": p_change[i], "sign_flipped": bool(flipped),
                     "r1": bool(flipped and p_change[i] < .05),
                     "r2": (p_before[i] < .05) != (p_after[i] < .05)})
    r1, r2 = sum(r["r1"] for r in rows), sum(r["r2"] for r in rows)
    models = list(original)
    tau = kendalltau([original[m].mean() for m in models], [corrected[m].mean() for m in models]).statistic
    verdict = ("모델 우열이 라벨에 따라 바뀐다" if r1 else
               "우열의 확실함이 바뀐다" if r2 else "결론이 바뀌는 것을 확인하지 못했다")
    return {"pairs": rows, "r1": r1, "r2": r2, "kendall_tau": float(tau), "verdict": verdict}


def load(metric) -> tuple[dict, dict]:
    """fold 별 점수를 읽는다. 라벨 지문이 섞이면 다른 fold·라벨을 비교하게 되므로 멈춘다."""
    scores, fingerprints = ({}, {}), (set(), set())
    for model, tags in TAGS.items():
        for side, tag in enumerate(tags):
            run = json.loads((RESULTS / f"cv_srbh_4class_{tag}.json").read_text(encoding="utf-8"))
            folds = sorted(run["fold_results"], key=lambda r: r["fold"])
            if [r["fold"] for r in folds] != [1, 2, 3, 4, 5]:
                raise ValueError(f"{tag}: fold 가 5개가 아님")
            scores[side][model] = np.array([metric(r) for r in folds])
            fingerprints[side].add(run["label_fingerprint"])
    if any(len(f) != 1 for f in fingerprints) or fingerprints[0] == fingerprints[1]:
        raise ValueError(f"라벨 지문이 맞지 않음: {fingerprints}")
    return scores


def main() -> int:
    metrics = {"macro_f1": lambda r: r["macro_f1"],
               "cmdi_f1": lambda r: r["per_class"]["CommandInjection"]["f1"]}
    result = {}
    for name, metric in metrics.items():
        original, corrected = load(metric)
        result[name] = compare(original, corrected) | {
            "scores": {m: {"original": original[m].tolist(), "corrected": corrected[m].tolist()} for m in TAGS}}
        out = result[name]
        print(f"\n[{name}] {'주 지표' if name == 'macro_f1' else '보조'} · R1 {out['r1']}쌍 · R2 {out['r2']}쌍 · "
              f"τ {out['kendall_tau']:.2f} → {out['verdict']}")
        for m in TAGS:
            print(f"  {m:13s} 원 {original[m].mean():.4f} 보정 {corrected[m].mean():.4f}")
        for r in out["pairs"]:
            print(f"  {r['pair']:28s} 원 {r['diff_original']:+.4f}(p {r['p_original']:.3f}) "
                  f"보정 {r['diff_corrected']:+.4f}(p {r['p_corrected']:.3f}) 변화 p {r['p_change']:.3f}"
                  f"{' R1' if r['r1'] else ''}{' R2' if r['r2'] else ''}{' 순서 바뀜' if r['sign_flipped'] else ''}")
    output = RESULTS / "relabel_rank_srbh_4class.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"저장: {output.relative_to(PROJECT_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
