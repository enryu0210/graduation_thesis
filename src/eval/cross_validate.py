"""
Phase 4/RQ1 보강 — 5-fold 교차검증 (docs/04 §6 "통계 검증" 항목 이행)

왜 필요한가:
    docs/04 §5 의 모델 순위는 단일 split(seed=42) 한 번의 결과다. 2026-07-18 재현 실험에서
    char-CNN 만 재실행 시 Accuracy 가 ±0.11pp 흔들렸고(cuDNN 비결정적 커널), 이 변동폭이
    RGB 채널 조합 간 차이(rb/cc/bd vs rb/ss/le 의 MCC 0.05pp)보다 **크다**.
    즉 "어느 조합/모델이 더 낫다"는 주장이 진짜 차이인지 노이즈인지 단일 split 으로는
    구분할 수 없다. → 같은 fold 위에서 설정들을 돌려 대응표본(paired) 비교를 가능하게 한다.

설계 결정:
    1) train/val/test 3분할을 하나의 풀(pool)로 합친 뒤 StratifiedKFold(k=5)로 재분할한다.
       fold 배정은 (라벨 배열, seed) 에만 의존하므로 **모든 설정이 정확히 같은 fold** 를 본다
       → paired t-test 의 전제(대응표본)가 성립한다. 라벨 지문을 저장해 정렬을 사후 검증한다.
    2) 각 fold 의 train 부분을 다시 90/10 으로 갈라 10% 를 조기종료용 val 로 쓴다.
       test fold 는 학습·조기종료에 일절 관여하지 않는다(누수 방지).
    3) 메모리: 풀 전체를 float32 로 올리면 RGB 기준 5GB 를 넘겨 OOM 위험이 있다.
       → 이미지는 uint8, 바이트 시퀀스는 int16 으로 들고 **배치 단위로만** 변환한다.

사용법:
    python src/eval/cross_validate.py --model cnn --channels rgb --rgb-encoders raw_byte,char_class,byte_delta
    python src/eval/cross_validate.py --model tfidf_rf
    → experiments/results/cv_{tag}.json (fold 별 전체 지표) 저장
    비교·유의성 판정은 cv_compare.py 가 담당한다(역할 분리).
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import pickle
import re
import sys
import time
from pathlib import Path

import numpy as np

# 이웃 모듈(src/models) import 경로 — train.py 와 동일한 관례를 따른다.
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "models"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "imaging"))

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.data.srbh_track import FIELD_COMBINATIONS, compose_fields, path_cmdi_mask

import metrics as M  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "experiments" / "results"
CHECKPOINT_DIR = PROJECT_ROOT / "experiments" / "checkpoints"

# 모델 종류별 입력 경로가 다르다(이미지 npz / 문자열 CSV / TF-IDF).
# ⚠️ train.py 의 IMAGE_MODELS 와 함께 갱신할 것(이미지 모델 추가 시 두 곳).
IMAGE_MODELS = {"cnn", "cnn_ee", "vit", "hybrid", "cnn_crop8", "cnn_gmp", "cnn_1d"}
TEXT_NN_MODELS = {"charcnn", "charcnn_tiny", "charcnn_k3", "charcnn_ee", "bilstm", "distilbert"}
# 바이트가 아니라 사전학습 토크나이저의 토큰 id 를 먹는 모델(사전 문서 E10). train.TEXT_MODELS 에는 넣지 않는다 —
# train.py 의 데이터 경로는 바이트 인코딩뿐이라 넣으면 바이트 id 가 조용히 토큰 id 로 들어간다.
TOKEN_MODELS = {"distilbert"}
TFIDF_MODELS = {"tfidf_logreg", "tfidf_rf"}
ALL_MODELS = IMAGE_MODELS | TEXT_NN_MODELS | TFIDF_MODELS

SPLITS = ("train", "val", "test")


# --------------------------------------------------------------------------
# 데이터 풀 구성
# --------------------------------------------------------------------------
def label_fingerprint(y: np.ndarray) -> str:
    """라벨 배열의 해시. 설정마다 풀 순서가 같은지(=fold 가 대응되는지) 검증하는 용도."""
    return hashlib.sha256(np.asarray(y, dtype=np.int64).tobytes()).hexdigest()[:16]


def save_fold_probabilities(path: Path, classes, y, fold_probabilities) -> None:
    """지표 JSON과 분리해 풀 인덱스와 확률의 대응을 검증한 뒤 저장한다."""
    labels = np.asarray(y, dtype=np.int64)
    arrays = {"classes": np.asarray(classes, dtype=str),
              "label_fingerprint": np.asarray(label_fingerprint(labels)), "y": labels}
    for k, fold in enumerate(fold_probabilities, start=1):
        for split in ("val", "test"):
            indices = np.asarray(fold[f"{split}_idx"], dtype=np.int64)
            probabilities = np.asarray(fold[f"{split}_probs"], dtype=np.float32)
            if indices.ndim != 1 or probabilities.shape != (len(indices), len(classes)):
                raise ValueError(f"fold {k} {split} 인덱스와 확률 모양이 맞지 않습니다.")
            if np.any(indices < 0) or np.any(indices >= len(labels)):
                raise ValueError(f"fold {k} {split} 인덱스가 풀 범위를 벗어났습니다.")
            arrays[f"{split}_idx_{k}"] = indices
            arrays[f"{split}_probs_{k}"] = probabilities
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)


def load_partial_fold(path: Path, key: dict) -> dict | None:
    """중단된 실행이 남긴 fold 결과를 돌려준다. 설정·라벨이 하나라도 다르면 섞지 않고 다시 학습한다."""
    if not path.exists():
        return None
    saved = pickle.loads(path.read_bytes())   # 이 스크립트가 로컬에 쓴 파일만 읽는다
    return saved if saved["key"] == key else None


def save_partial_fold(path: Path, key: dict, result: dict, probabilities: dict | None) -> None:
    """fold 하나가 끝날 때마다 남긴다 — PC 를 꺼도 잃는 것은 학습 중이던 fold 하나뿐이다."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(pickle.dumps({"key": key, "result": result, "probabilities": probabilities}))
    tmp.replace(path)   # 쓰는 도중 꺼져도 반쪽 파일이 완료된 fold 로 읽히지 않게 한다


def embeddings_tag(tag, enabled, train=False):
    """기존 확률을 보존하도록 표현을 저장하는 실행만 별도 이름을 쓴다.

    train 표현까지 저장하는 실행(G6 거리 점수의 참조 분포용)은 `_embtr` 로 갈라
    기존 `_emb` 산출물을 덮어쓰지 않는다."""
    if not enabled:
        return tag
    return tag + ("_embtr" if train else "_emb")


def save_fold_embeddings(path, classes, y, fold_probabilities, splits=("val", "test")):
    """풀 인덱스와 표현의 대응을 확인해 라우터의 행 순서 오류를 막는다.

    splits=("train",) 이면 fold 내부 train 표현을 별도 파일로 남긴다 — 기존 cvemb 파일의
    엄격한 키 검사(gate_g3_cv.load_embeddings)를 깨지 않기 위해 파일을 나눈다."""
    labels = np.asarray(y, dtype=np.int64)
    arrays = {"classes": np.asarray(classes, dtype=str), "y": labels,
              "label_fingerprint": np.asarray(label_fingerprint(labels))}
    for k, fold in enumerate(fold_probabilities, 1):
        for split in splits:
            indices = np.asarray(fold[f"{split}_idx"])
            emb = np.asarray(fold[f"{split}_emb"], dtype=np.float32)
            if (indices.ndim != 1 or not len(indices)
                    or not np.issubdtype(indices.dtype, np.integer)
                    or (indices < 0).any() or (indices >= len(labels)).any()
                    or len(np.unique(indices)) != len(indices)
                    or emb.shape != (len(indices), 128) or not np.isfinite(emb).all()):
                raise ValueError(f"fold {k} {split} 인덱스와 표현이 잘못되었습니다.")
            arrays[f"{split}_idx_{k}"] = indices.astype(np.int64)
            arrays[f"{split}_emb_{k}"] = emb
        if np.intersect1d(fold["val_idx"], fold["test_idx"]).size:
            raise ValueError(f"fold {k} val과 test가 겹칩니다.")
        if "train" in splits and np.intersect1d(
                fold["train_idx"], np.concatenate([fold["val_idx"], fold["test_idx"]])).size:
            raise ValueError(f"fold {k} train이 val/test와 겹칩니다.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as saved:
        np.savez_compressed(saved, **arrays)


def load_image_pool(track: str, text: str, side: int, channels: str,
                    encoders: tuple[str, ...] | None, *,
                    fields: str | None = None, exclude_test: bool = False):
    """train/val/test npz 를 순서대로 이어붙여 (images uint8, y, classes) 풀을 만든다."""
    import data_image

    if fields is not None:
        from src.imaging.payload_to_image import payload_to_image, payload_to_rgb_image
        from channel_encoders import DEFAULT_RGB_ENCODERS

        texts, y, classes = load_text_pool(track, text, fields=fields, exclude_test=exclude_test)
        started = time.perf_counter()
        shape = (len(texts), side, side) + ((3,) if channels == "rgb" else ())
        # 중간 이미지 리스트를 만들지 않아 전체 풀의 메모리 복제를 피한다.
        images = np.empty(shape, dtype=np.uint8)
        for i, payload in enumerate(texts):
            images[i] = (payload_to_rgb_image(payload, side=side,
                                               encoders=encoders or DEFAULT_RGB_ENCODERS)
                         if channels == "rgb" else payload_to_image(payload, side=side))
        print(f"  메모리 이미지 변환: {time.perf_counter() - started:.3f}초")
        return images, y, classes

    xs, ys, classes = [], [], None
    for split in (SPLITS[:2] if exclude_test else SPLITS):
        x, y, cls = data_image.load_split(track, split, text, side, channels, encoders)
        xs.append(x)
        ys.append(y)
        # 클래스 순서가 split 마다 다르면 라벨 정수의 의미가 어긋난다 → 즉시 중단.
        if classes is not None and list(cls) != list(classes):
            raise ValueError(f"split 간 클래스 순서 불일치: {classes} vs {cls}")
        classes = cls
    return np.concatenate(xs, axis=0), np.concatenate(ys, axis=0), list(classes)


def load_text_pool(track: str, text: str, *, fields: str | None = None,
                   exclude_test: bool = False):
    """train/val/test CSV 를 이어붙여 (texts list[str], y, classes) 풀을 만든다.

    라벨 정수화는 이미지 트랙과 동일한 sorted(unique) 규칙을 쓴다(data_text 위임).
    단 클래스 순서는 **풀 전체**로 정해야 split 별 결측 클래스 문제가 없다.
    """
    import pandas as pd
    from data_text import csv_path, load_text_split

    if fields is not None and (track != "srbh_4class" or text != "raw"):
        raise ValueError("필드 조합은 srbh_4class의 raw 입력에서만 허용됩니다.")

    texts: list[str] = []
    labels: list = []
    for split in (SPLITS[:2] if exclude_test else SPLITS):
        if fields is None:
            t, lab = load_text_split(track, split, text)
        else:
            # NA 같은 리터럴과 숫자 형태 원문도 바이트 단위로 보존한다.
            frame = pd.read_csv(csv_path(track, split), encoding="utf-8",
                                dtype=str, keep_default_na=False)
            t, lab = compose_fields(frame, fields), frame["label"]
        texts.extend(t)
        labels.append(lab)
    labels_all = pd.concat(labels, ignore_index=True)
    classes = sorted(labels_all.unique())
    code = {name: i for i, name in enumerate(classes)}
    y = labels_all.map(code).to_numpy(dtype=np.int64)
    return texts, y, classes


def relabel_path_cmdi(texts: list[str], y: np.ndarray, classes: list[str]) -> np.ndarray:
    """E17: 경로 명령 삽입(SQLi·Normal 라벨) 행을 CmdI 로 바꾼 새 라벨 배열(원본 y 는 건드리지 않는다)."""
    names = [classes[i] for i in y]
    mask = np.array(path_cmdi_mask(texts, names))
    relabeled = y.copy()
    relabeled[mask] = classes.index("CommandInjection")
    moved = collections.Counter(classes[i] for i in y[mask])
    print(f"  E17 라벨 보정 → CmdI {int(mask.sum()):,}행 {dict(moved)}")
    return relabeled


# --------------------------------------------------------------------------
# SR-BH 필드 조합의 추가 보고
# --------------------------------------------------------------------------
def load_pool_strata(track: str, exclude_test: bool = False) -> np.ndarray:
    """텍스트가 필드 조합마다 달라지므로 원래 split과 row_id로 출처를 연결한다."""
    import pandas as pd
    from data_text import csv_path
    from src.analysis.srbh_normal_strata import STRATA

    path = PROJECT_ROOT / "data" / "processed" / f"{track}_normal_strata.csv"
    if not path.is_file():
        raise FileNotFoundError(
            f"Normal 출처 층 CSV가 없습니다: {path}. "
            "python src/analysis/srbh_normal_strata.py로 먼저 생성하세요.")
    sources = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")
    required = {"split", "row_id", "normal_source"}
    if not required <= set(sources.columns):
        raise ValueError(f"Normal 출처 층 CSV 필수 컬럼 누락: {sorted(required - set(sources.columns))}")
    if sources.duplicated(["split", "row_id"]).any():
        raise ValueError("Normal 출처 층 CSV의 (split,row_id)가 중복되었습니다.")
    lookup = sources.set_index(["split", "row_id"])["normal_source"]
    strata = []
    for split in (SPLITS[:2] if exclude_test else SPLITS):
        frame = pd.read_csv(csv_path(track, split), dtype=str, keep_default_na=False,
                            encoding="utf-8", usecols=["row_id", "label"])
        keys = pd.MultiIndex.from_arrays([[split] * len(frame), frame["row_id"]])
        aligned = lookup.reindex(keys).to_numpy()
        normal = frame["label"].eq("Normal").to_numpy()
        missing = normal & ~np.isin(aligned, STRATA)
        if missing.any():
            row_ids = frame.loc[missing, "row_id"].head(5).tolist()
            raise ValueError(f"{split} Normal 출처 층 누락 또는 잘못된 값: "
                             f"{int(missing.sum())}행, row_id 예시={row_ids}")
        strata.extend(np.where(normal, aligned, ""))
    return np.asarray(strata)


def count_input_conflicts(texts, labels) -> dict:
    """같은 라벨의 반복은 허용하고 서로 다른 라벨이 공유하는 입력만 센다."""
    import pandas as pd

    frame = pd.DataFrame({"text": texts, "label": labels})
    label_counts = frame.groupby("text", sort=False)["label"].nunique()
    conflicting = label_counts.index[label_counts >= 2]
    return {"n_conflicting_texts": int(len(conflicting)),
            "n_conflicting_rows": int(frame["text"].isin(conflicting).sum())}


def fold_strata_report(y_true, y_pred, classes, strata) -> dict:
    """기존 예측을 클래스명으로 되돌려 공통 층별 계산에 전달한다."""
    from src.analysis.srbh_normal_strata import fpr_by_stratum

    names = np.asarray(classes)
    return fpr_by_stratum(names[y_true], names[y_pred], strata)


def pool_strata_reports(fold_results) -> dict:
    """fold 평균 대신 도수를 합쳐 작은 층의 Wilson 구간을 다시 계산한다."""
    from src.analysis.srbh_normal_strata import STRATA

    pooled = {}
    for name in (*STRATA, "all"):
        n = sum(result["fpr_by_stratum"][name]["n"] for result in fold_results)
        alarms = sum(result["fpr_by_stratum"][name]["false_alarms"] for result in fold_results)
        pooled[name] = {"n": n, "false_alarms": alarms, "fpr": M.wilson_ci(alarms, n)}
    return pooled


# --------------------------------------------------------------------------
# 메모리 절약형 Dataset (uint8/int16 보관 → 배치에서 변환)
# --------------------------------------------------------------------------
def make_lazy_image_dataset(images: np.ndarray, labels: np.ndarray):
    """(N,H,W) 또는 (N,H,W,3) uint8 을 그대로 들고, 꺼낼 때만 float(0~1)로 바꾼다.

    train.py 의 make_torch_dataset 은 풀 전체를 float32 로 복제하는데(RGB 20만 장 ≈ 5.5GB),
    CV 는 fold 마다 데이터셋을 다시 만들어 OOM 위험이 크다. 값 자체는 동일하고
    메모리 표현만 다르므로 학습 결과는 바뀌지 않는다.
    """
    import torch
    from torch.utils.data import Dataset

    if images.ndim == 3:                       # gray (N,H,W) → (N,1,H,W)
        x = torch.from_numpy(images).unsqueeze(1)
    elif images.ndim == 4 and images.shape[-1] == 3:   # rgb HWC → CHW
        x = torch.from_numpy(images).permute(0, 3, 1, 2).contiguous()
    else:
        raise ValueError(f"지원하지 않는 이미지 배열 형태입니다: {images.shape}")
    y = torch.from_numpy(labels.astype(np.int64))

    class LazyImages(Dataset):
        def __len__(self):
            return x.shape[0]

        def __getitem__(self, i):
            return x[i].float().div(255.0), y[i]

    return LazyImages()


def make_lazy_seq_dataset(seqs: np.ndarray, labels: np.ndarray):
    """(N,L) int16 바이트 시퀀스를 들고, 꺼낼 때만 int64(Embedding 요구 dtype)로 바꾼다.

    int64 로 풀 전체를 들면 20만×2304×8B ≈ 3.7GB → int16 이면 1/4 로 줄어든다.
    값 범위는 0~256 이라 int16 으로 무손실이다.
    """
    import torch
    from torch.utils.data import Dataset

    x = torch.from_numpy(seqs)
    y = torch.from_numpy(labels.astype(np.int64))

    class LazySeqs(Dataset):
        def __len__(self):
            return x.shape[0]

        def __getitem__(self, i):
            return x[i].long(), y[i]

    return LazySeqs()


def encode_byte_matrix_int16(texts: list[str], max_len: int) -> np.ndarray:
    """문자열 리스트 → (N,max_len) int16 바이트 시퀀스(패딩 0, 바이트값+1).

    data_text.encode_byte_sequence 와 **동일 규칙**이되 dtype 만 int16 이다
    (풀 전체를 int64 로 들면 메모리 초과 — 위 make_lazy_seq_dataset 주석 참조).
    """
    matrix = np.zeros((len(texts), max_len), dtype=np.int16)
    for i, text in enumerate(texts):
        raw = text.encode("utf-8", errors="replace")[:max_len]
        if raw:
            matrix[i, : len(raw)] = np.frombuffer(raw, dtype=np.uint8).astype(np.int16) + 1
    return matrix


# --------------------------------------------------------------------------
# fold 단위 학습·평가
# --------------------------------------------------------------------------
def inner_train_val_split(y_trainval: np.ndarray, val_ratio: float, seed: int):
    """fold 의 train 부분을 (train, val) 로 층화 분할한다 — 조기종료 전용 val 확보."""
    from sklearn.model_selection import StratifiedShuffleSplit

    splitter = StratifiedShuffleSplit(n_splits=1, test_size=val_ratio, random_state=seed)
    tr_rel, va_rel = next(splitter.split(np.zeros(len(y_trainval)), y_trainval))
    return tr_rel, va_rel


# 가리는 순서가 묶음을 정한다: 긴 토큰(세션·해시) → 긴 16진수 → 남은 숫자열.
_TEMPLATE_MASKS = ((re.compile(r"[A-Za-z0-9_\-]{16,}"), "T"), (re.compile(r"[0-9a-fA-F]{8,}"), "H"),
                   (re.compile(r"\d+"), "N"))


def template_groups(texts) -> np.ndarray:
    """요청 → 템플릿 묶음 번호(T5). 값만 다른 요청을 한 묶음으로 본다.

    같은 템플릿이 학습과 시험에 함께 들어가면 점수가 암기로 부풀 수 있어 묶음 단위로 fold 를 가른다.
    """
    import pandas as pd

    keys = []
    for text in texts:
        for pattern, mark in _TEMPLATE_MASKS:
            text = pattern.sub(mark, text)
        keys.append(text)
    return pd.factorize(pd.Series(keys, dtype=object))[0]


def inner_group_split(y_trainval: np.ndarray, groups_trainval: np.ndarray, val_ratio: float, seed: int):
    """묶음 분할용 내부 val — 조기종료가 시험 fold 와 같은 처지(처음 보는 템플릿)에서 멈추도록 val 도 묶음으로 가른다."""
    from sklearn.model_selection import StratifiedGroupKFold

    splitter = StratifiedGroupKFold(n_splits=round(1 / val_ratio), shuffle=True, random_state=seed)
    return next(splitter.split(np.zeros(len(y_trainval)), y_trainval, groups_trainval))


def aux_head_probs(model, loader, device) -> np.ndarray:
    """charcnn_ee 보조 헤드의 softmax. loader 는 shuffle=False 여야 확률 행이 인덱스와 맞는다."""
    import torch

    model.eval()
    with torch.no_grad():
        return np.concatenate([torch.softmax(model.forward_heads(xb.to(device))[0], dim=1).cpu().numpy()
                               for xb, _ in loader])


def run_fold_torch(model_name: str, pool_x, y, classes, tr_idx, va_idx, te_idx,
                   args, is_image: bool, pool_strata=None, fold_probabilities=None) -> dict:
    """torch 모델(cnn/charcnn/bilstm) 한 fold 학습 → test fold 지표 반환."""
    import torch
    from torch.utils.data import DataLoader
    import data_image
    import train as T

    make_ds = make_lazy_image_dataset if is_image else make_lazy_seq_dataset
    train_ds = make_ds(pool_x[tr_idx], y[tr_idx])
    val_ds = make_ds(pool_x[va_idx], y[va_idx])
    test_ds = make_ds(pool_x[te_idx], y[te_idx])

    class_weights = data_image.compute_class_weights(y[tr_idx], len(classes))
    device = T.get_device()

    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size, shuffle=False, num_workers=0)
    test_loader = DataLoader(test_ds, batch_size=args.batch_size, shuffle=False, num_workers=0)

    # 이미지 채널 수는 배열 형태에서 추론(train.py 와 동일 규칙).
    in_channels = 3 if (is_image and pool_x.ndim == 4 and pool_x.shape[-1] == 3) else 1
    model = T.build_model(model_name, len(classes), in_channels=in_channels,
                          patch=args.patch).to(device)
    if model_name == "cnn_ee":
        # train.py 와 같은 규칙: CV 지표는 **조기종료를 끈** 전 깊이 기준이다.
        # 임계값은 val 에서 고르는 운영점이라 CV(설정 간 비교)에서는 켜면 안 된다.
        import cnn as cnn_mod
        model.exit_threshold = cnn_mod.NO_EARLY_EXIT

    model, best_val_f1, best_epoch = T.fit(
        model, train_loader, val_loader, classes, class_weights, device,
        epochs=args.epochs, lr=args.lr, patience=args.patience,
    )

    t0 = time.perf_counter()
    y_true, y_pred, y_score = T.evaluate(model, test_loader, device)
    infer_sec = time.perf_counter() - t0

    result = M.compute_metrics(y_true, y_pred, classes, y_score=y_score)
    result["throughput_samples_per_sec"] = float(len(y_true) / infer_sec) if infer_sec > 0 else None
    result["best_val_macro_f1"] = float(best_val_f1)
    result["best_epoch"] = int(best_epoch)
    if pool_strata is not None:
        result["fpr_by_stratum"] = fold_strata_report(
            y_true, y_pred, classes, pool_strata[te_idx])

    if args.save_probs:
        # fit이 복원한 best 가중치로만 평가하며 test 확률은 기존 추론값을 재사용한다.
        _, _, val_score = T.evaluate(model, val_loader, device)
        fold = {"val_idx": va_idx, "val_probs": val_score,
                "test_idx": te_idx, "test_probs": y_score}
        if model_name == "charcnn_ee":
            # DL-C: 보조 헤드 확률이 1차(넘김 판단) 입력이다. 본 헤드와 같은 행 순서로 남긴다.
            for split, loader in (("val", val_loader), ("test", test_loader)):
                fold[f"{split}_aux_probs"] = aux_head_probs(model, loader, device)
        if getattr(args, "save_embeddings", False):
            from src.eval.extract_embeddings import extract_loader_embeddings
            # 두 loader 모두 shuffle=False이므로 확률과 같은 행 순서가 유지된다.
            for split, loader in (("val", val_loader), ("test", test_loader)):
                emb, probs = extract_loader_embeddings(model, loader, device)
                if not np.allclose(probs, fold[f"{split}_probs"], atol=1e-5, rtol=0):
                    raise ValueError(f"{split} 표현과 확률의 대응이 다릅니다.")
                fold[f"{split}_emb"] = emb
            if getattr(args, "save_train_embeddings", False):
                # 학습용 train_loader 는 shuffle=True 라 행 순서가 깨진다 → 순서 고정 loader 를 따로 만든다.
                train_eval_loader = DataLoader(train_ds, batch_size=args.batch_size,
                                               shuffle=False, num_workers=0)
                fold["train_idx"] = tr_idx
                fold["train_emb"], _ = extract_loader_embeddings(model, train_eval_loader, device)
                del train_eval_loader
        fold_probabilities.append(fold)

    if getattr(args, "model_dir", None) is not None:
        # 변형 입력에 1차를 다시 돌리는 분석(E15)용. fold 번호는 test 인덱스와 함께 저장해 정렬을 검증할 수 있게 한다.
        args.model_dir.mkdir(parents=True, exist_ok=True)
        fold_no = len(fold_probabilities)   # 위에서 이번 fold 를 막 붙였다 → 1-기반 fold 번호
        torch.save({"state_dict": model.state_dict(), "model": model_name, "test_idx": te_idx},
                   args.model_dir / f"fold{fold_no}.pt")

    # fold 마다 GPU 메모리를 반납하지 않으면 5폴드 누적으로 OOM 이 난다.
    del model, train_ds, val_ds, test_ds, train_loader, val_loader, test_loader
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return result


def run_fold_tfidf(model_name: str, texts: list[str], y, classes, tr_idx, te_idx,
                   args, pool_strata=None) -> dict:
    """TF-IDF + 전통 ML 한 fold 학습 → test fold 지표 반환(조기종료 없음 → val 불필요)."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from baseline_tfidf import build_classifier

    clf_name = model_name.replace("tfidf_", "")
    train_texts = [texts[i] for i in tr_idx]
    test_texts = [texts[i] for i in te_idx]

    # 벡터라이저는 **train fold 에만** 적합시킨다(test 어휘 누수 방지).
    vectorizer = TfidfVectorizer(
        analyzer="char_wb", ngram_range=(2, 4), max_features=args.max_features, lowercase=False,
    )
    X_train = vectorizer.fit_transform(train_texts)
    X_test = vectorizer.transform(test_texts)

    clf = build_classifier(clf_name, len(classes))
    t0 = time.perf_counter()
    clf.fit(X_train, y[tr_idx])
    fit_sec = time.perf_counter() - t0

    t0 = time.perf_counter()
    y_pred = clf.predict(X_test)
    infer_sec = time.perf_counter() - t0
    y_score = clf.predict_proba(X_test)

    result = M.compute_metrics(y[te_idx], y_pred, classes, y_score=y_score)
    result["throughput_samples_per_sec"] = float(len(te_idx) / infer_sec) if infer_sec > 0 else None
    result["fit_seconds"] = float(fit_sec)
    if pool_strata is not None:
        result["fpr_by_stratum"] = fold_strata_report(
            y[te_idx], y_pred, classes, pool_strata[te_idx])
    return result


# --------------------------------------------------------------------------
# 메인
# --------------------------------------------------------------------------
def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    parser = argparse.ArgumentParser(description="RQ1 5-fold 교차검증 (설정 1개 실행)")
    parser.add_argument("--model", required=True, choices=sorted(ALL_MODELS))
    parser.add_argument("--track", default="payload_4class",
                        choices=["payload_4class", "payload_4class_csicnorm", "csic_binary", "srbh_4class",
                                 "ustc_flow_binary"])
    parser.add_argument("--text", default="raw", choices=["raw", "decoded"])
    parser.add_argument("--exclude-test", action="store_true", help="test를 읽지 않고 train+val만 사용")
    parser.add_argument("--fields", choices=list(FIELD_COMBINATIONS), default=None)
    parser.add_argument("--save-probs", action="store_true", help="torch 모델의 fold별 val/test 확률 저장")
    parser.add_argument("--save-models", action="store_true",
                        help="fold 별 best 가중치를 experiments/checkpoints/cv/{tag}/ 에 저장(tag 에 _ckpt, E15)")
    parser.add_argument("--save-embeddings", action="store_true", help="CNN GAP 표현을 확률과 함께 저장")
    parser.add_argument("--save-train-embeddings", action="store_true",
                        help="fold 내부 train 표현도 cvembtr_*.npz 로 저장(--save-embeddings 필요, G6 참조 분포)")
    parser.add_argument("--side", type=int, default=48)
    parser.add_argument("--channels", default="gray", choices=["gray", "rgb"])
    parser.add_argument("--rgb-encoders", default="raw_byte,char_class,local_entropy")
    parser.add_argument("--patch", default="8x8", help="ViT 패치 '높이x너비'(--model vit 전용)")
    parser.add_argument("--max-len", type=int, default=48 * 48)
    parser.add_argument("--max-tokens", type=int, default=None,
                        help="토큰 모델(distilbert) 입력 토큰 수(기본 512, E12 의 원 설정은 128 · tag _tok{N})")
    parser.add_argument("--max-features", type=int, default=20000, help="TF-IDF 특징 수")
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--val-ratio", type=float, default=0.1,
                        help="fold train 중 조기종료용 val 비율")
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--balance", action="store_true",
                        help="fold 내부 train 만 클래스 균형 언더샘플링(T11: 고정 split 의 _bal 1차를 CV 로 재현, tag _bal)")
    parser.add_argument("--relabel-path-cmdi", action="store_true",
                        help="SR-BH 경로 명령 삽입(SQLi·Normal 라벨)을 CmdI 로 보정(E17, 텍스트 모델 전용, tag _rlp)")
    parser.add_argument("--original-folds", action="store_true",
                        help="보정 라벨로 학습하되 fold·내부 val 은 원 라벨로 배정 — 원 라벨 실행과 짝 비교(X4, tag _rlpo)")
    parser.add_argument("--group-template", action="store_true",
                        help="같은 템플릿이 한 fold 에만 들어가는 층화 묶음 분할(T5, tag _gtpl)")
    args = parser.parse_args()
    if args.balance and args.model in TFIDF_MODELS:
        parser.error("--balance 는 torch 모델에서만 지원합니다.")
    if args.group_template and args.model in TFIDF_MODELS:
        parser.error("--group-template 은 torch 모델에서만 지원합니다.")
    if args.save_models and (not args.save_probs or args.model in TFIDF_MODELS):
        parser.error("--save-models 는 torch 모델의 --save-probs 실행에서만 씁니다(운영점을 같은 실행 확률로 고르므로).")
    if args.save_embeddings and (not args.save_probs or args.model != "cnn"):
        parser.error("--save-embeddings는 --model cnn --save-probs와 함께 사용해야 합니다.")
    if args.save_train_embeddings and not args.save_embeddings:
        parser.error("--save-train-embeddings는 --save-embeddings와 함께 사용해야 합니다.")
    if args.save_probs and args.model in TFIDF_MODELS:
        parser.error("--save-probs는 torch 모델에서만 허용됩니다.")
    # 바이트 모델의 --max-len 과 섞여 조용히 무시되는 일을 막는다.
    if args.max_tokens is not None and args.model not in TOKEN_MODELS:
        parser.error("--max-tokens 는 토큰 모델(distilbert)에서만 허용됩니다(바이트 모델은 --max-len).")
    if args.fields is not None and (args.track != "srbh_4class" or args.text != "raw"):
        parser.error("--fields는 --track srbh_4class --text raw에서만 허용됩니다.")

    if args.relabel_path_cmdi and (args.track != "srbh_4class" or args.text != "raw" or args.fields is not None
                                   or args.model in IMAGE_MODELS):
        # 규칙이 F2 원문(text_raw)의 경로를 읽으므로 다른 입력·이미지 풀에는 걸 수 없다.
        parser.error("--relabel-path-cmdi 는 srbh_4class · raw · F2(기본 입력) · 텍스트 모델에서만 허용됩니다.")

    if args.original_folds and (not args.relabel_path_cmdi or args.group_template):
        parser.error("--original-folds 는 --relabel-path-cmdi 의 일반 fold 실행에서만 씁니다.")

    from sklearn.model_selection import StratifiedKFold

    encoders = tuple(name.strip() for name in args.rgb_encoders.split(","))
    is_image = args.model in IMAGE_MODELS
    is_tfidf = args.model in TFIDF_MODELS

    # 기존 tag 규칙은 그대로 쓰되 긴 학습 전에 새 산출물의 충돌을 확인한다.
    from tagging import build_tag
    tag = build_tag(
        args.track, args.model, args.text,
        channels=args.channels if is_image else "gray",
        encoders=encoders if is_image else None,
        patch=args.patch if args.model == "vit" else None,
        lr=args.lr, fields=args.fields, sealed_test=args.exclude_test,
        cv_seed=args.seed, group_template=args.group_template, balance=args.balance,
        max_tokens=args.max_tokens, patience=args.patience, relabel=args.relabel_path_cmdi,
        original_folds=args.original_folds,
    )
    tag = embeddings_tag(tag, args.save_embeddings, args.save_train_embeddings)
    if args.save_models:
        # 다시 학습한 값은 cuDNN 비결정성으로 기존 cvprobs 와 조금 다르다 → 이름을 갈라 기존 산출물을 지킨다(E15).
        tag += "_ckpt"
        args.model_dir = CHECKPOINT_DIR / "cv" / tag
        if (RESULTS_DIR / f"cv_{tag}.json").exists():
            parser.error(f"가중치 저장 실행의 산출물이 이미 있습니다: cv_{tag}.json (덮어쓰지 않습니다)")
    if args.save_embeddings:
        targets = [RESULTS_DIR / f"{prefix}_{tag}.{ext}"
                   for prefix, ext in (("cv", "json"), ("cvprobs", "npz"), ("cvemb", "npz"),
                                       ("cvembtr", "npz"))]
        if any(path.exists() for path in targets):
            parser.error("표현 저장 실행의 산출물이 이미 있습니다. 덮어쓰지 않습니다.")

    print(f"=== 5-fold CV: model={args.model} track={args.track} "
          f"channels={args.channels if is_image else '-'} ===")

    # 1) 풀 구성
    if is_image:
        pool_x, y, classes = load_image_pool(args.track, args.text, args.side,
                                             args.channels, encoders,
                                             fields=args.fields, exclude_test=args.exclude_test)
        pool_texts = None
    else:
        pool_texts, y, classes = load_text_pool(args.track, args.text,
                                                 fields=args.fields, exclude_test=args.exclude_test)
        pool_x = None
        original_y = y
        if args.relabel_path_cmdi:
            y = relabel_path_cmdi(pool_texts, y, classes)

    pool_strata = None
    if args.track == "srbh_4class" and args.fields is not None:
        # 학습 전에 누락을 발견해야 긴 CV 실행 뒤 보고서가 비는 일을 막는다.
        pool_strata = load_pool_strata(args.track, args.exclude_test)
        conflict_texts = pool_texts
        if is_image:
            conflict_texts, _, _ = load_text_pool(
                args.track, args.text, fields=args.fields, exclude_test=args.exclude_test)
        input_conflicts = count_input_conflicts(conflict_texts, y)

    if args.model in TOKEN_MODELS:
        import text_models
        print("  토큰 인코딩 중...")
        max_tokens = args.max_tokens or text_models.DISTILBERT_MAX_TOKENS
        pool_x, truncated_upper = text_models.encode_token_matrix_int16(pool_texts, max_tokens)
        print(f"  최대 {max_tokens} 토큰 · 끝까지 찬 행 {truncated_upper:,} (잘림 상한)")
    elif not is_image and not is_tfidf:
        print("  바이트 시퀀스 인코딩 중...")
        pool_x = encode_byte_matrix_int16(pool_texts, args.max_len)

    fp = label_fingerprint(y)
    print(f"  풀 크기={len(y):,} classes={classes} 라벨지문={fp}")
    fold_y = original_y if args.original_folds else y
    if args.original_folds:
        # 라벨은 _rlp 와 같아도 fold 가 다르다 → 지문을 갈라 cv_compare 가 둘을 짝지으려 하면 멈추게 한다.
        fp += f"@{label_fingerprint(fold_y)}"

    # 2) fold 배정 — (y, seed) 에만 의존 → 모든 설정이 같은 fold 를 본다.
    groups = None
    if args.group_template:
        from sklearn.model_selection import StratifiedGroupKFold

        # 이미지 풀은 npz 라 원문이 없다 → 같은 순서로 이어붙인 텍스트 풀에서 묶음을 만든다.
        group_texts = pool_texts if pool_texts is not None else load_text_pool(
            args.track, args.text, fields=args.fields, exclude_test=args.exclude_test)[0]
        if len(group_texts) != len(y):
            raise ValueError("템플릿 묶음용 텍스트 풀과 학습 풀의 길이가 다릅니다.")
        groups = template_groups(group_texts)
        print(f"  템플릿 묶음 {groups.max() + 1:,}개")
        skf = StratifiedGroupKFold(n_splits=args.folds, shuffle=True, random_state=args.seed)
        folds = list(skf.split(np.zeros(len(y)), y, groups))
    else:
        skf = StratifiedKFold(n_splits=args.folds, shuffle=True, random_state=args.seed)
        folds = list(skf.split(np.zeros(len(y)), fold_y))

    import train as T
    fold_results = []
    fold_probabilities = [] if args.save_probs else None
    # fold 마다 시드를 새로 고정하므로 fold 단위로 끊었다 이어도 절차가 같다.
    # 표현 저장 실행은 fold 결과가 수 GB 라, TF-IDF 는 금방 끝나서 제외한다.
    partial_dir = None if (is_tfidf or args.save_embeddings) else CHECKPOINT_DIR / "cv_partial" / tag
    partial_key = {"labels": fp, **{name: str(value) for name, value in vars(args).items()}}
    for k, (trval_idx, te_idx) in enumerate(folds, start=1):
        partial_path = partial_dir / f"fold{k}.pkl" if partial_dir else None
        done = load_partial_fold(partial_path, partial_key) if partial_path else None
        if done is not None:
            print(f"\n--- fold {k}/{args.folds} 이어하기: 저장된 결과 사용 ---")
            fold_results.append(done["result"])
            if fold_probabilities is not None:
                fold_probabilities.append(done["probabilities"])
            continue
        # 시드는 fold 마다 다르게(재현 가능하게) 줘서 초기값 우연을 분산시킨다.
        T.set_seed(args.seed + k)
        t0 = time.perf_counter()
        print(f"\n--- fold {k}/{args.folds} (train+val={len(trval_idx):,} test={len(te_idx):,}) ---")

        if is_tfidf:
            res = run_fold_tfidf(args.model, pool_texts, y, classes, trval_idx, te_idx, args,
                                 pool_strata=pool_strata)
        else:
            if groups is None:
                tr_rel, va_rel = inner_train_val_split(fold_y[trval_idx], args.val_ratio, args.seed + k)
            else:
                # 묶음 분할은 (train, val) 순서로 돌려준다 — val 이 1/n_splits 쪽이다.
                tr_rel, va_rel = inner_group_split(y[trval_idx], groups[trval_idx], args.val_ratio,
                                                   args.seed + k)
            if args.balance:
                # val·fold-test 는 실분포 그대로 둔다 — train.py --balance 와 같은 규칙(train 만 줄인다).
                tr_rel = tr_rel[T.balance_train_indices(y[trval_idx][tr_rel], args.seed + k)]
            res = run_fold_torch(args.model, pool_x, y, classes,
                                 trval_idx[tr_rel], trval_idx[va_rel], te_idx,
                                 args, is_image=is_image, pool_strata=pool_strata,
                                 fold_probabilities=fold_probabilities)
        res["fold"] = k
        res["elapsed_sec"] = round(time.perf_counter() - t0, 1)
        fold_results.append(res)
        if partial_path:
            save_partial_fold(partial_path, partial_key, res,
                              fold_probabilities[-1] if fold_probabilities else None)
        print(f"  fold {k}: " + M.format_summary(args.model, res))

    # 3) fold 간 요약(평균±표준편차) — 유의성 판정은 cv_compare.py 담당
    # ⚠️ Phase 13: mcc 제거, 기준 지표는 macro_f1(docs/13 §1.4). pauc·ece 를 새로 실었다.
    keys = ["accuracy", "macro_f1", "pr_auc_macro"]
    summary = {}
    for key in keys:
        vals = [r[key] for r in fold_results if isinstance(r.get(key), (int, float))]
        if vals:
            summary[key] = {"mean": float(np.mean(vals)), "std": float(np.std(vals, ddof=1)),
                            "per_fold": [float(v) for v in vals]}

    # 중첩 딕셔너리 안에 있는 지표들은 따로 꺼낸다(fold 간 평균을 내려면 평탄화가 필요).
    #   경로 → cv 요약 키. 값이 None 인 fold 가 섞이면(예: 한 클래스만 있는 fold)
    #   해당 지표는 요약에서 빼 버린다 — 일부 fold 만 있는 평균은 비교를 오염시킨다.
    nested = {
        "benign_evasion_rate": ("attack_focused", "benign_evasion_rate"),
        "pauc": ("operating_points", "pauc"),
        "ece": ("calibration", "ece"),
    }
    for out_key, (parent, child) in nested.items():
        vals = [r[parent][child] for r in fold_results
                if isinstance(r.get(parent), dict)
                and isinstance(r[parent].get(child), (int, float))]
        if len(vals) == len(fold_results):
            summary[out_key] = {"mean": float(np.mean(vals)), "std": float(np.std(vals, ddof=1)),
                                "per_fold": [float(v) for v in vals]}

    # 저 FPR 운영 지점의 TPR — 목표 FPR 별로 별도 키(tpr_at_fpr_0.01 등)로 싣는다.
    for i, target in enumerate(M.TARGET_FPRS):
        vals = [r["operating_points"]["tpr_at_fpr"][i]["tpr"] for r in fold_results
                if isinstance(r.get("operating_points"), dict)
                and isinstance(r["operating_points"]["tpr_at_fpr"][i].get("tpr"), (int, float))]
        if len(vals) == len(fold_results):
            summary[f"tpr_at_fpr_{target:g}"] = {
                "mean": float(np.mean(vals)), "std": float(np.std(vals, ddof=1)),
                "per_fold": [float(v) for v in vals]}

    # tag 규칙은 tagging.build_tag 단일 진실 소스를 쓴다(train.py 와 자동으로 일치).
    # ⚠️ Phase 11 방어 arm 의 CV 는 아직 미지원이다 — cross_validate 는 npz 풀에서 fold 를
    #    나누는데, 증강은 원문 텍스트가 필요해 풀 구성 자체가 달라진다(docs/10 §7.4, §10).
    #    지원 전까지는 방어 arm 판정을 단일 split 효과 크기로만 한다(docs/10 §6).
    payload = {
        "model": args.model,
        "tag": tag,
        "folds": args.folds,
        "seed": args.seed,
        "label_fingerprint": fp,   # 설정 간 fold 정렬 검증용
        "classes": classes,
        "n_pool": int(len(y)),
        "config": {"track": args.track, "text": args.text, "side": args.side,
                   "channels": args.channels if is_image else None,
                   "rgb_encoders": list(encoders) if (is_image and args.channels == "rgb") else None,
                   "epochs": args.epochs, "batch_size": args.batch_size, "lr": args.lr,
                   "val_ratio": args.val_ratio, "fields": args.fields,
                   "max_tokens": (args.max_tokens or 512) if args.model in TOKEN_MODELS else None,
                   "exclude_test": args.exclude_test,
                   "group_template": args.group_template, "original_folds": args.original_folds,
                   "n_template_groups": int(groups.max() + 1) if groups is not None else None,
                   "save_probs": args.save_probs,
                   "pool_splits": list(SPLITS[:2] if args.exclude_test else SPLITS)},
        "summary": summary,
        "fold_results": fold_results,
    }
    if pool_strata is not None:
        payload["fpr_by_stratum_pooled"] = pool_strata_reports(fold_results)
        payload["input_conflicts"] = input_conflicts
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULTS_DIR / f"cv_{tag}.json"
    if args.save_probs:
        save_fold_probabilities(RESULTS_DIR / f"cvprobs_{tag}.npz", classes, y,
                                fold_probabilities)
        if args.model == "charcnn_ee":
            # 같은 형식의 별도 파일로 두면 넘김 분석 도구가 1차·2차 cvprobs 두 개로 그대로 읽는다.
            aux = [{"val_idx": f["val_idx"], "val_probs": f["val_aux_probs"],
                    "test_idx": f["test_idx"], "test_probs": f["test_aux_probs"]} for f in fold_probabilities]
            save_fold_probabilities(RESULTS_DIR / f"cvprobs_{tag}_aux.npz", classes, y, aux)

    if args.save_embeddings:
        save_fold_embeddings(RESULTS_DIR / f"cvemb_{tag}.npz", classes, y, fold_probabilities)
    if args.save_train_embeddings:
        save_fold_embeddings(RESULTS_DIR / f"cvembtr_{tag}.npz", classes, y, fold_probabilities,
                             splits=("train",))

    # JSON 은 "이 실행이 끝났다"는 표시로 쓰이므로 확률 파일까지 다 쓴 뒤 마지막에 남긴다.
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    if partial_dir:
        # 남겨 두면 나중의 재실행이 새 학습 대신 이 값을 읽는다.
        for path in partial_dir.glob("fold*.pkl"):
            path.unlink()

    print(f"\n=== {tag} 완료 → {out.name} ===")
    for key, s in summary.items():
        print(f"  {key:22} {s['mean']:.4f} ± {s['std']:.4f}")


if __name__ == "__main__":
    main()
