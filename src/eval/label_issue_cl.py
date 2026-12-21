"""X2 — Confident Learning(CL)은 SR-BH 경로 명령 라벨 특이점을 찾는가 (판정 규칙: docs/paper_revision/03_prereg_v2.md §X2)

왜 필요한가:
    심사에서 "cleanlab 같은 자동 라벨 오류 탐지를 돌리면 되지 않나?"를 묻는다(EXPERIMENT_OPTIONS W6).
    경로 명령 행은 위치로 일관되게 라벨이 붙어 모델이 그 라벨을 '맞히도록' 외운다. 그러면 확신도에 기대는
    CL 에는 오류로 보이지 않을 것이다(가설). 무작위로 뒤집은 라벨은 외울 규칙이 없어 CL 이 잘 찾는다 — 이 대조로
    "CL 이 원래 못 찾는 데이터"가 아니라 "체계적 라벨이라 못 찾는다"를 가른다.

단계:
    --control  (CPU, 수 분) TF-IDF+LR 을 원 라벨·무작위 뒤집기 라벨로 5-fold 재적합해 확률을 저장
    --analyze  기존 cvprobs(char-CNN·DistilBERT) + 대조 확률에 CL 을 적용해 재현율을 내고 판정

CL 은 cleanlab 의 find_label_issues(filter_by='prune_by_noise_rate') 기본 동작을 numpy 로 옮겼다(새 의존성 금지).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for extra in (PROJECT_ROOT, PROJECT_ROOT / "src" / "models"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

RESULTS = PROJECT_ROOT / "experiments" / "results"
OUTPUT = RESULTS / "x2_confident_learning_srbh_4class.json"
TAIL_AUDIT = PROJECT_ROOT / "docs" / "audit" / "srbh_tail_label_audit.csv"
PREREG = PROJECT_ROOT / "docs" / "paper_revision" / "03_prereg_v2.md"
CONTROL_SEED = 42


# --------------------------------------------------------------------------
# Confident Learning (Northcutt 외 2021) — 순수 numpy
# --------------------------------------------------------------------------
def confident_joint(labels: np.ndarray, probs: np.ndarray) -> np.ndarray:
    """C[i, j] = 라벨 i 인데 '확신 있게' j 로 보이는 행 수.

    클래스별 임계값 t_j = 라벨 j 행의 p_j 평균. 임계값을 넘는 클래스가 여럿이면 확률이 가장 큰 쪽에 센다.
    """
    n_classes = probs.shape[1]
    thresholds = np.array([probs[labels == j, j].mean() for j in range(n_classes)])
    above = probs >= thresholds - 1e-6          # cleanlab 과 같은 작은 여유(부동소수 동률 처리)
    counted = above.any(1)
    picked = np.where(above, probs, -np.inf).argmax(1)
    joint = np.zeros((n_classes, n_classes), int)
    np.add.at(joint, (labels[counted], picked[counted]), 1)
    return joint


def calibrated_counts(joint: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """행 합이 실제 라벨 수가 되도록 비례 보정 — 임계값 때문에 세지 못한 행을 채운 추정 계수."""
    label_counts = np.bincount(labels, minlength=joint.shape[0])
    row = np.maximum(joint.sum(1, keepdims=True), 1)
    return joint / row * label_counts[:, None]


def find_label_issues(labels: np.ndarray, probs: np.ndarray) -> dict:
    """세 가지 표시 방식을 함께 낸다. 주 방법 = prune_by_noise_rate(사전 고정)."""
    labels = np.asarray(labels, dtype=np.int64)
    if probs.ndim != 2 or len(labels) != len(probs):
        raise ValueError("labels 와 probs 의 모양이 맞지 않습니다.")
    n_classes = probs.shape[1]
    joint = confident_joint(labels, probs)
    counts = np.rint(calibrated_counts(joint, labels)).astype(int)
    prune = np.zeros(len(labels), bool)
    for i in range(n_classes):
        rows = np.flatnonzero(labels == i)
        for j in range(n_classes):
            if j == i or counts[i, j] == 0:
                continue
            # 여백 p_j − p_i 가 큰(= j 쪽으로 기운) 순서로 n·Q[i][j] 행을 표시한다.
            margin = probs[rows, j] - probs[rows, i]
            take = rows[np.argsort(-margin, kind="stable")[: counts[i, j]]]
            prune[take] = True
    predicted = probs.argmax(1)
    prune &= predicted != labels                 # cleanlab 기본: 예측이 라벨과 같으면 표시를 거둔다

    thresholds = np.array([probs[labels == j, j].mean() for j in range(n_classes)])
    above = probs >= thresholds - 1e-6
    picked = np.where(above, probs, -np.inf).argmax(1)
    offdiag = above.any(1) & (picked != labels)
    return {"prune_by_noise_rate": prune, "cj_offdiag": offdiag, "argmax": predicted != labels,
            "suggested": predicted, "confident_joint": joint}


def recall(flags: np.ndarray, target: np.ndarray) -> dict:
    hit, total = int(np.sum(flags & target)), int(np.sum(target))
    return {"flagged": hit, "n": total, "recall": hit / total if total else None, "wilson95": wilson(hit, total)}


def wilson(k: int, n: int, z: float = 1.96) -> list | None:
    if n == 0:
        return None
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(centre - half, 6), round(centre + half, 6)]


# --------------------------------------------------------------------------
# 데이터
# --------------------------------------------------------------------------
def load_pool():
    from src.data.srbh_track import path_cmdi_mask
    from src.eval import cross_validate as CV

    texts, y, classes = CV.load_text_pool("srbh_4class", "raw", exclude_test=True)
    path_rows = np.array(path_cmdi_mask(texts, [classes[i] for i in y]))
    return texts, np.asarray(y), list(classes), path_rows


def pooled_oof(probs: dict) -> np.ndarray:
    """fold-test 확률을 풀 인덱스 순서로 펼친다(모든 행이 정확히 한 번 test 였는지 검사)."""
    n = len(probs["y"])
    out = np.full((n, len(probs["classes"])), np.nan)
    for k in range(1, 6):
        out[probs[f"test_idx_{k}"]] = probs[f"test_probs_{k}"]
    if np.isnan(out).any():
        raise ValueError("fold-test 가 풀 전체를 덮지 않습니다.")
    return out


def random_flip(y: np.ndarray, eligible: np.ndarray, count: int, n_classes: int, seed: int):
    """eligible 행 중 count 개를 골라 다른 클래스 하나로 균등 무작위 변경 → (새 라벨, 뒤집은 행 마스크)."""
    rng = np.random.default_rng(seed)
    chosen = rng.choice(np.flatnonzero(eligible), size=count, replace=False)
    noisy = y.copy()
    noisy[chosen] = (y[chosen] + rng.integers(1, n_classes, size=count)) % n_classes   # +1~K-1 → 항상 다른 클래스
    flipped = np.zeros(len(y), bool)
    flipped[chosen] = True
    return noisy, flipped


def control_path(kind: str) -> Path:
    return RESULTS / f"x2_tfidflr_{kind}_oof_srbh_4class.npz"


def fit_control() -> None:
    """원 라벨·무작위 뒤집기 라벨 각각으로 TF-IDF+LR 5-fold. fold 는 원 라벨로 갈라 두 실행이 같은 행을 본다."""
    from sklearn.model_selection import StratifiedKFold

    from src.eval import cross_validate as CV
    from src.eval import linear_stage1 as LS

    texts, y, classes, path_rows = load_pool()
    texts = np.asarray(texts, dtype=object)
    noisy, flipped = random_flip(y, ~path_rows, int(path_rows.sum()), len(classes), CONTROL_SEED)
    folds = list(StratifiedKFold(n_splits=LS.FOLDS, shuffle=True, random_state=LS.SEED).split(np.zeros(len(y)), y))
    for kind, labels in (("original", y), ("randomflip", noisy)):
        out = np.full((len(y), len(classes)), np.nan)
        for k, (trval, test) in enumerate(folds, start=1):
            # linear_stage1 과 같은 내부 train(내부 val 은 버림) → 원 라벨판은 기존 tfidflr 와 같은 조건.
            train = trval[CV.inner_train_val_split(y[trval], LS.VAL_RATIO, LS.SEED + k)[0]]
            started = time.perf_counter()
            model = LS.build_pipeline("tfidflr", len(classes)).fit(texts[train], labels[train])
            out[test] = model.predict_proba(texts[test])
            print(f"[{kind}] fold {k} {time.perf_counter() - started:.0f}s", flush=True)
        np.savez_compressed(control_path(kind), probs=out, labels=labels, flipped=flipped,
                            label_fingerprint=CV.label_fingerprint(y))


# --------------------------------------------------------------------------
# 분석·판정
# --------------------------------------------------------------------------
def evaluate(labels, probs, path_rows, extra_targets: dict, cmdi: int) -> dict:
    found = find_label_issues(labels, probs)
    row = {"n": int(len(labels)), "confident_joint": found["confident_joint"].tolist()}
    for method in ("prune_by_noise_rate", "cj_offdiag", "argmax"):
        flags = found[method]
        entry = {"flag_rate_all": float(flags.mean()), "P": recall(flags, path_rows),
                 "baseline_nonP": recall(flags, ~path_rows)}
        hit = flags & path_rows
        entry["P_suggested_cmdi_share"] = float(np.mean(found["suggested"][hit] == cmdi)) if hit.any() else None
        for name, mask in extra_targets.items():
            entry[name] = recall(flags, mask)
        row[method] = entry
    # 외웠는가: P 행에서 모델이 원 라벨에 준 확률(자기 확률) 분포 — CL 이 못 보는 이유의 직접 증거.
    self_conf = probs[np.arange(len(labels)), labels]
    row["self_confidence_median"] = {"P": float(np.median(self_conf[path_rows])),
                                     "nonP": float(np.median(self_conf[~path_rows]))}
    row["argmax_is_label_P"] = float(np.mean(probs[path_rows].argmax(1) == labels[path_rows]))
    return row


def tail_targets(texts: list[str], path_rows: np.ndarray) -> dict:
    import csv

    from src.data.srbh_track import _decode

    with open(TAIL_AUDIT, encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    n = len(texts)
    wrong, correct = np.zeros(n, bool), np.zeros(n, bool)
    for r in rows:
        i = int(r["pool_index"])
        # 감사 CSV 의 풀 인덱스가 지금 풀과 같은 행인지 원문으로 확인 — 어긋나면 엉뚱한 행을 센다.
        # 감사 CSV 의 text 는 사람이 읽도록 두 번 디코딩하고 길면 잘라 저장했다 → 같은 디코딩의 앞부분으로 비교.
        if not r["text"] or not _decode(texts[i]).startswith(r["text"]):
            raise ValueError(f"꼬리 감사 pool_index {i} 의 원문이 현재 풀과 다릅니다.")
        (correct if r["judgment"] == "correct" else wrong)[i] = True
    return {"tail_wrong_or_doubtful": wrong, "tail_correct": correct,
            "tail_wrong_or_doubtful_nonP": wrong & ~path_rows}


def verdict(primary: dict, control: dict) -> dict:
    r_p = primary["prune_by_noise_rate"]["P"]["recall"]
    r_r = control["prune_by_noise_rate"]["random_flip"]["recall"]
    r_p_ctrl = control["prune_by_noise_rate"]["P"]["recall"]
    if r_r < 0.5:
        call = "판정 불가(대조에서 무작위 오류도 못 찾음)"
    elif r_p < 0.5 and r_r - r_p >= 0.30:
        call = "CL 은 이 특이점을 놓친다(가설 지지)"
    elif r_p >= 0.8:
        call = "CL 이 찾는다(가설 기각)"
    else:
        call = "부분 탐지(기술만)"
    return {"recall_P_charcnn_s42": r_p, "recall_R_control": r_r, "recall_P_control_run": r_p_ctrl,
            "gap_R_minus_P": r_r - r_p, "call": call}


def analyze() -> dict:
    from src.eval import dl_a
    from src.eval import dl_cascade as DC
    from src.eval import cross_validate as CV

    texts, y, classes, path_rows = load_pool()
    cmdi = classes.index("CommandInjection")
    tails = tail_targets(texts, path_rows)
    fingerprint = CV.label_fingerprint(y)
    sources = {"charcnn_s42": DC.load_cvprobs("charcnn", seed=42), "charcnn_s43": DC.load_cvprobs("charcnn", seed=43),
               "distilbert_s42": dl_a.load_npz(dl_a.distilbert_cvprobs(42)),
               "distilbert_s43": dl_a.load_npz(dl_a.distilbert_cvprobs(43))}
    models = {}
    for name, probs in sources.items():
        if str(probs["label_fingerprint"]) != fingerprint:
            raise ValueError(f"{name} 의 라벨 지문이 현재 풀과 다릅니다.")
        models[name] = evaluate(y, pooled_oof(probs), path_rows, tails, cmdi)

    for kind in ("original", "randomflip"):
        with np.load(control_path(kind), allow_pickle=False) as saved:
            if str(saved["label_fingerprint"]) != fingerprint:
                raise ValueError("대조 확률의 라벨 지문이 현재 풀과 다릅니다(--control 을 다시 실행).")
            labels, probs, flipped = saved["labels"], saved["probs"], saved["flipped"]
        targets = {"random_flip": flipped} if kind == "randomflip" else {}
        models[f"tfidflr_{kind}"] = evaluate(labels, probs, path_rows, {**targets, **tails}, cmdi)

    return {"experiment": "X2", "prereg_sha256": hashlib.sha256(PREREG.read_bytes()).hexdigest(),
            "classes": classes, "pool_n": int(len(y)), "P_n": int(path_rows.sum()),
            "P_by_label": {c: int(np.sum(path_rows & (y == i))) for i, c in enumerate(classes)},
            "models": models, "verdict": verdict(models["charcnn_s42"], models["tfidflr_randomflip"])}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--control", action="store_true", help="TF-IDF+LR 원 라벨·무작위 뒤집기 5-fold 적합(CPU)")
    parser.add_argument("--analyze", action="store_true", help="CL 적용·판정 → JSON")
    args = parser.parse_args()
    if not (args.control or args.analyze):
        parser.error("--control 또는 --analyze 를 고르세요.")
    if args.control:
        fit_control()
    if args.analyze:
        result = analyze()
        OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(result["verdict"], ensure_ascii=False, indent=2))
        print(f"저장: {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
