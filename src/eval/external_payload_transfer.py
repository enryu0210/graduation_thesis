"""X5-b — SR-BH 밖의 셸 명령 페이로드를 경로·쿼리에 넣었을 때 원·보정 라벨 모델이 잡는가.

X3 은 SR-BH 안의 명령만 옮겼으므로 "보정 규칙이 고른 문자열을 외웠을 뿐"이라는 반론이 남는다.
그래서 X3 의 가중치를 그대로 두고(새 학습 없음) 바깥 페이로드로 다시 잰다.
규칙·판정 기준은 docs/paper_revision/03_prereg_v2.md §X5-b 에 자료를 받기 전에 고정했다.

실행: python src/eval/external_payload_transfer.py <페이로드 txt> [<txt> ...]   (데이터로만 읽는다)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import quote

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.data.srbh_track import CMD_PATTERN, SQL_PATTERN, _decode  # noqa: E402
from src.eval.position_counterfactual import (CMDI, FORMS, RESULTS, TAGS, fold_predict,  # noqa: E402
                                              query_to_path, split_uri)

OUTPUT = RESULTS / "external_payload_transfer_srbh_4class.json"
N_TEMPLATES, N_BOOT, SEED = 20, 2000, 42
MIN_GAIN, MAX_LOSS, MIN_LEN = 0.20, 0.05, 4


def select_payloads(lines: list[str], pool: list[str]) -> tuple[list[str], dict]:
    """중복·짧은 것·SR-BH 에 이미 있는 것을 뺀다. 겹치면 '외부'라고 말할 수 없다."""
    unique = list(dict.fromkeys(line.strip() for line in lines if line.strip()))
    long_enough = [p for p in unique if len(_decode(p)) >= MIN_LEN]
    haystack = "\x00".join(_decode(t) for t in pool)
    kept = [p for p in long_enough if _decode(p) not in haystack]
    return kept, {"lines": len(lines), "unique": len(unique), "too_short": len(unique) - len(long_enough),
                  "in_srbh": len(long_enough) - len(kept), "kept": len(kept)}


def pick_templates(texts: list[str], labels: np.ndarray) -> list[tuple[str, int]]:
    """명령·SQL 흔적이 없고 값 있는 인자를 가진 정상 요청 → (요청, 바꿀 인자 번호)."""
    found = []
    for i in np.where(labels == "Normal")[0]:
        args = split_uri(texts[i])[0].partition("?")[2].split("&")
        index = next((j for j, a in enumerate(args) if a.partition("=")[2]), None)
        decoded = _decode(texts[i])
        if index is not None and not CMD_PATTERN.search(decoded) and not SQL_PATTERN.search(decoded):
            found.append((texts[i], index))
    chosen = np.random.default_rng(SEED).choice(len(found), N_TEMPLATES, replace=False)
    return [found[i] for i in np.sort(chosen)]


def place(template: str, index: int, payload: str) -> dict[str, str]:
    """한 틀에 페이로드를 넣은 쿼리판과 두 경로판."""
    uri, body = split_uri(template)
    path, _, query = uri.partition("?")
    args = query.split("&")
    args[index] = args[index].partition("=")[0] + "=" + quote(payload, safe="/")
    in_query = f"{path}?{'&'.join(args)}"
    return {"query": in_query + body, **{f: query_to_path(in_query, index, f) + body for f in FORMS}}


def gain(corrected: np.ndarray, original: np.ndarray) -> dict:
    """페이로드별 비율의 차이. 틀·fold 는 같은 페이로드의 반복이라 재표집 단위는 페이로드다."""
    diff = corrected - original
    draws = np.random.default_rng(SEED).integers(0, len(diff), (N_BOOT, len(diff)))
    lo, hi = np.percentile(diff[draws].mean(1), [2.5, 97.5])
    return {"original": float(original.mean()), "corrected": float(corrected.mean()),
            "diff": float(diff.mean()), "lo": float(lo), "hi": float(hi)}


def verdict(rates: dict) -> dict:
    """rates[(모델, 라벨, 위치)] = 페이로드별 CmdI 비율."""
    out = {"T1_path_gain": {}, "T2_query_kept": {}}
    for m in ("charcnn", "distilbert"):
        for f in FORMS:
            row = gain(rates[m, "corrected", f], rates[m, "original", f])
            out["T1_path_gain"][f"{m}/{f}"] = {**row, "pass": row["diff"] >= MIN_GAIN and row["lo"] > 0}
        row = gain(rates[m, "corrected", "query"], rates[m, "original", "query"])
        out["T2_query_kept"][m] = {**row, "pass": row["lo"] > -MAX_LOSS}
    return out


def main() -> None:
    import torch
    from src.eval import cross_validate as CV

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", type=Path)
    files = parser.parse_args().files
    texts, y, classes = CV.load_text_pool("srbh_4class", "raw", exclude_test=True)
    lines = [line for f in files for line in f.read_text(encoding="utf-8", errors="replace").splitlines()]
    payloads, counts = select_payloads(lines, texts)
    print(counts, flush=True)
    if not payloads:
        raise SystemExit("남은 페이로드가 없다")
    templates = pick_templates(texts, np.asarray(classes)[y])
    placed = [place(t, i, p) for p in payloads for t, i in templates]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    target, rates, went_to = classes.index(CMDI), {}, {}
    where = ("query", *FORMS)
    batch = [row[w] for w in where for row in placed]
    for (model, label), tag in TAGS.items():
        pred = np.stack([fold_predict(tag, model, k, batch, device)[0] for k in range(1, 6)])
        pred = pred.reshape(5, len(where), len(payloads), N_TEMPLATES)
        for j, w in enumerate(where):
            rates[model, label, w] = (pred[:, j] == target).mean(axis=(0, 2))
            went_to[f"{model}/{label}/{w}"] = np.bincount(pred[:, j].ravel(), minlength=len(classes)).tolist()
        print(f"{model}/{label} 채점 완료", flush=True)

    # 정규식에 걸리는 쪽의 이득은 보정 정의를 배운 결과일 수 있어 나눠서 싣는다(판정에는 안 쓴다).
    hit = np.array([bool(CMD_PATTERN.search(_decode(quote(p, safe="/")))) for p in payloads])
    split = {name: {"n": int(m.sum()), "rates": {"/".join(k): float(v[m].mean()) for k, v in rates.items()}}
             for name, m in (("pattern_hit", hit), ("pattern_miss", ~hit)) if m.any()}
    result = {"classes": classes, "counts": counts, "verdict": verdict(rates), "by_pattern": split,
              "predicted": went_to}
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("verdict", "by_pattern")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
