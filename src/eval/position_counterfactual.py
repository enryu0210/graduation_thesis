"""X3 — 같은 셸 명령을 경로와 쿼리 사이로 옮겼을 때 예측이 바뀌는가(위치 반사실).

SR-BH 원 라벨은 쿼리의 셸 명령만 CmdI 로 적고 경로의 셸 명령은 SQLi·Normal 로 적었다(docs/14 §8.45).
그 라벨로 배운 모델이 '명령'이 아니라 '위치'를 외웠다면, 명령을 그대로 두고 자리만 옮겨도 답이 바뀐다.
원 라벨 모델과 보정 라벨 모델(fold 는 똑같이 원 라벨로 배정)을 같은 요청 짝으로 비교한다.
규칙·판정 기준은 docs/paper_revision/03_prereg_v2.md §X3 에 학습 전에 고정했다.

  --count   : (모델 없음) 짝 수와 이동본이 조건을 지키는지 확인
  --analyze [--seed N] : fold 가중치로 원본·이동본을 채점하고 판정(GPU 권장)
  --summary : 시드 42·43·44 의 판정을 합쳐 '반복되는가'를 판정(§X3-R, 모델 없음)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for extra in (PROJECT_ROOT, PROJECT_ROOT / "src" / "models"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))
from src.data.srbh_track import CMD_PATTERN, SQL_PATTERN, _decode, path_cmdi_mask  # noqa: E402
from src.eval import cross_validate as CV  # noqa: E402
from src.eval.cv_compare import holm_bonferroni  # noqa: E402
from src.eval.gate_confirm import corrected_t  # noqa: E402
from src.eval.metrics import wilson_ci  # noqa: E402

RESULTS = PROJECT_ROOT / "experiments/results"
CKPT_DIR = PROJECT_ROOT / "experiments/checkpoints/cv"
OUTPUT = RESULTS / "position_counterfactual_srbh_4class.json"
TAGS = {("charcnn", "original"): "srbh_4class_charcnn_raw_sealed_ckpt",
        ("charcnn", "corrected"): "srbh_4class_charcnn_raw_rlpo_sealed_ckpt",
        ("distilbert", "original"): "srbh_4class_distilbert_raw_lr2e-05_sealed_ckpt",
        ("distilbert", "corrected"): "srbh_4class_distilbert_raw_lr2e-05_rlpo_sealed_ckpt"}
SEEDS = (42, 43, 44)   # 42 는 이미 본 결과라 '반복됨'은 43·44 로만 판정한다(§X3-R)
FORMS = ("slash", "encoded")
N_CONTROL, SEED = 3000, 42
CMDI = "CommandInjection"
MIN_GAP, MIN_BERT_GAP, STABLE = 0.20, 0.05, 0.05


def seed_tags(seed: int) -> dict:
    """시드별 가중치 폴더 이름. cross_validate 와 같은 규칙(42 는 접미사 생략)이라야 학습 결과를 찾는다."""
    return {key: tag if seed == 42 else tag.replace("_ckpt", f"_s{seed}_ckpt") for key, tag in TAGS.items()}


def seed_output(seed: int) -> Path:
    return OUTPUT if seed == 42 else OUTPUT.with_name(f"{OUTPUT.stem}_s{seed}.json")


def query_to_path(uri: str, index: int, form: str) -> str:
    """쿼리 인자 하나를 빼서 그 값을 경로 끝에 붙인다. 이름은 버리고 나머지 인자는 그대로 둔다.

    수집된 경로 삽입이 '/' 를 '%2F' 로 적은 것과 그대로 적은 것이 라벨이 갈렸으므로(X1) 두 형태를 모두 만든다.
    """
    path, _, query = uri.partition("?")
    args = query.split("&")
    value = args.pop(index).partition("=")[2]
    if form == "encoded":
        value = value.replace("/", "%2F")
    else:
        value = value.replace("%2F", "/").replace("%2f", "/")
    return f"{path.rstrip('/')}/{value}" + ("?" + "&".join(args) if args else "")


def path_to_query(uri: str) -> str:
    """경로 문자열을 글자 그대로 쿼리 인자 하나의 값으로 둔다.

    X1 의 이동은 서버가 같은 바이트로 풀도록 다시 인코딩했지만, 여기서는 모델이 보는 글자가 같아야
    '자리만 바꿨다'가 성립한다. 인자를 둘로 쪼개는 날것의 '&' 만 인코딩한다.
    """
    return "/blog/?x=" + uri.partition("?")[0].replace("&", "%26")


def split_uri(text: str) -> tuple[str, str]:
    uri, _, body = text.partition("\n")
    return uri, "\n" + body


def build_pairs(texts: list[str], labels: np.ndarray) -> dict[str, tuple[np.ndarray, list[str]]]:
    """묶음 이름 → (풀 인덱스, 이동본). 원본은 texts[인덱스]."""
    q2p = {form: [] for form in FORMS}
    q2p_idx = []
    for i in np.where(labels == CMDI)[0]:
        uri, body = split_uri(texts[i])
        path, _, query = uri.partition("?")
        hits = [j for j, arg in enumerate(query.split("&")) if CMD_PATTERN.search(_decode(arg))]
        if len(hits) != 1 or CMD_PATTERN.search(_decode(path)) or CMD_PATTERN.search(_decode(body)):
            continue
        q2p_idx.append(i)
        for form in FORMS:
            q2p[form].append(query_to_path(uri, hits[0], form) + body)
    pairs = {f"q2p_{form}": (np.array(q2p_idx), q2p[form]) for form in FORMS}

    p2q_idx = np.where(path_cmdi_mask(texts, labels.tolist()))[0]
    moved = [split_uri(texts[i]) for i in p2q_idx]
    pairs["p2q"] = (p2q_idx, [path_to_query(uri) + body for uri, body in moved])

    # 대조: 명령도 SQL 도 없는 정상 요청을 같은 방식으로 옮긴다 → 이동 자체가 예측을 흔드는 정도.
    rng = np.random.default_rng(SEED)
    clean = [i for i in np.where(labels == "Normal")[0]
             if not CMD_PATTERN.search(_decode(texts[i])) and not SQL_PATTERN.search(_decode(texts[i]))]
    with_arg = [i for i in clean if any(a.partition("=")[2] for a in split_uri(texts[i])[0].partition("?")[2].split("&"))]
    chosen = np.sort(rng.choice(with_arg, min(N_CONTROL, len(with_arg)), replace=False))
    for form in FORMS:
        out = []
        for i in chosen:
            uri, body = split_uri(texts[i])
            index = next(j for j, a in enumerate(uri.partition("?")[2].split("&")) if a.partition("=")[2])
            out.append(query_to_path(uri, index, form) + body)
        pairs[f"control_q2p_{form}"] = (chosen, out)
    chosen = np.sort(rng.choice(clean, min(N_CONTROL, len(clean)), replace=False))
    parts = [split_uri(texts[i]) for i in chosen]
    pairs["control_p2q"] = (chosen, [path_to_query(uri) + body for uri, body in parts])
    return pairs


def check_pairs(texts: list[str], pairs: dict) -> dict:
    """이동본에서 명령이 정말 목적지에만 있는지 — 아니면 '위치만 바꿨다'고 말할 수 없다."""
    report = {}
    for name, (idx, moved) in pairs.items():
        row = {"n": len(idx), "unique_moved": len(set(moved)),
               "changed": int(sum(texts[i] != m for i, m in zip(idx, moved)))}
        uris = [split_uri(m)[0].partition("?") for m in moved]
        row["cmd_in_path"] = sum(bool(CMD_PATTERN.search(_decode(p))) for p, _, _ in uris)
        row["cmd_in_query"] = sum(bool(CMD_PATTERN.search(_decode(q))) for _, _, q in uris)
        report[name] = row
    return report


def fold_predict(tag: str, model: str, k: int, texts: list[str], device) -> tuple[np.ndarray, np.ndarray]:
    """저장된 fold 가중치로 예측 → (예측 클래스, 그 fold 의 test 인덱스)."""
    import torch
    import train as T
    from src.models import text_models

    saved = torch.load(CKPT_DIR / f"{tag.removesuffix('_ckpt')}_ckpt" / f"fold{k}.pt",
                       map_location=device, weights_only=False)
    net = T.build_model(saved["model"], 4).to(device)
    net.load_state_dict(saved["state_dict"])
    net.eval()
    x = (text_models.encode_token_matrix_int16(texts, 512)[0] if model == "distilbert"
         else CV.encode_byte_matrix_int16(texts, 48 * 48))
    # 길이순으로 묶어 짧은 요청이 긴 요청만큼 패딩되지 않게 한다. 256·무정렬은 GPU 메모리(16GB)를 넘겨 멈춘 듯 느렸다.
    order = np.argsort((x != 0).sum(1), kind="stable")
    pred = np.empty(len(x), dtype=np.int64)
    with torch.no_grad():
        for rows in np.array_split(order, max(1, -(-len(order) // 64))):
            pred[rows] = net(torch.from_numpy(x[rows]).to(device).long()).argmax(1).cpu().numpy()
    return pred, np.asarray(saved["test_idx"])


def flip_rates(before, after, fold, target: int, n_classes: int) -> dict:
    """원본을 target 으로 맞힌 짝 가운데, 옮긴 뒤 target 이 아닌 비율과 어디로 갔는지."""
    base = before == target
    n, lost = int(base.sum()), int((base & (after != target)).sum())
    per_fold = [float(np.mean(after[base & (fold == k)] != target)) if (base & (fold == k)).any() else None
                for k in range(1, 6)]
    return {"n_base": n, "n_flip": lost, "rate": lost / n if n else None, "wilson": wilson_ci(lost, n) if n else None,
            "to": np.bincount(after[base], minlength=n_classes).tolist(), "per_fold": per_fold}


def verdict(rates: dict) -> dict:
    """rates[(모델, 라벨, 형태)] = flip_rates 결과. 기준은 §X3."""
    keys = [(m, f) for m in ("charcnn", "distilbert") for f in FORMS]

    def gaps(high, low):
        return np.subtract(high["per_fold"], low["per_fold"])

    j1 = {}
    for m, f in keys:
        o, c = rates[m, "original", f], rates[m, "corrected", f]
        j1[f"{m}/{f}"] = {"gap": o["rate"] - c["rate"], **corrected_t(gaps(o, c))}
    # 차이가 모든 fold 에서 똑같으면 분산 0 으로 p 가 없다 → 유의하다고 세지 않는다(보수적).
    for row, p in zip(j1.values(), holm_bonferroni([1.0 if r["p"] is None else r["p"] for r in j1.values()])):
        row["p_holm"] = p
        row["pass"] = bool(row["gap"] >= MIN_GAP and p < 0.05)
    j2 = {}
    for f in FORMS:
        b, c = rates["distilbert", "original", f], rates["charcnn", "original", f]
        j2[f] = {"gap": b["rate"] - c["rate"], **corrected_t(gaps(b, c))}
    for row, p in zip(j2.values(), holm_bonferroni([1.0 if r["p"] is None else r["p"] for r in j2.values()])):
        row["p_holm"] = p
        row["pass"] = bool(row["gap"] >= MIN_BERT_GAP and p < 0.05)
    j3 = {f"{m}/{f}": {"upper": rates[m, "corrected", f]["wilson"]["hi"],
                       "pass": bool(rates[m, "corrected", f]["wilson"]["hi"] <= STABLE)} for m, f in keys}
    return {"J1_label_causes_flip": j1, "J2_bert_flips_more": j2, "J3_corrected_stable": j3}


def summarize(by_seed: dict[int, dict]) -> dict:
    """시드별 결과를 합친다. 시드끼리 같은 요청을 나눠 쓰므로 15개 fold 를 독립으로 보고 검정하지 않는다."""
    new = [s for s in SEEDS if s != 42]
    repeat = {}
    for rule in next(iter(by_seed.values()))["verdict"]:
        repeat[rule] = {}
        for cell in by_seed[42]["verdict"][rule]:
            passed = {s: by_seed[s]["verdict"][rule][cell]["pass"] for s in SEEDS}
            hits = sum(passed[s] for s in new)
            repeat[rule][cell] = {"pass_by_seed": passed,
                                  "verdict": ("not_repeated", "seed_dependent", "repeated")[hits]}
    rates = {}
    for cell in by_seed[42]["q2p"]:
        values = [by_seed[s]["q2p"][cell]["rate"] for s in SEEDS]
        rates[cell] = {"by_seed": values, "mean": float(np.mean(values)), "min": min(values), "max": max(values)}
    return {"seeds": list(SEEDS), "repeat": repeat, "flip_rate": rates}


def analyze(seed: int = 42) -> dict:
    import torch

    texts, y, classes = CV.load_text_pool("srbh_4class", "raw", exclude_test=True)
    labels = np.asarray(classes)[y]
    pairs = build_pairs(texts, labels)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    fold = np.zeros(len(y), int)
    preds = {}
    for (model, label), tag in seed_tags(seed).items():
        for k in range(1, 6):
            test_idx = np.asarray(torch.load(CKPT_DIR / tag / f"fold{k}.pt", map_location="cpu",
                                             weights_only=False)["test_idx"])
            if fold[test_idx].any() and not (fold[test_idx] == k).all():
                raise ValueError(f"{tag} fold{k}: 다른 실행과 test 행이 다르다 → 짝 비교 불가")
            fold[test_idx] = k
            for name, (idx, moved) in pairs.items():
                mine = np.isin(idx, test_idx)
                batch = [texts[i] for i in idx[mine]] + [m for m, keep in zip(moved, mine) if keep]
                pred = fold_predict(tag, model, k, batch, device)[0]
                store = preds.setdefault((model, label, name), np.full((2, len(idx)), -1))
                store[:, mine] = pred.reshape(2, -1)
            print(f"{model}/{label} fold {k}", flush=True)
        print(f"{model}/{label} 채점 완료", flush=True)
    if any((p < 0).any() for p in preds.values()):
        raise ValueError("어느 fold 의 test 에도 없는 짝이 있다")

    c, normal, n = classes.index(CMDI), classes.index("Normal"), len(classes)
    rates = {(m, lab, f): flip_rates(*preds[m, lab, f"q2p_{f}"], fold[pairs[f"q2p_{f}"][0]], c, n)
             for (m, lab) in TAGS for f in FORMS}
    result = {"seed": seed, "classes": classes, "pairs": check_pairs(texts, pairs), "verdict": verdict(rates),
              "q2p": {"/".join(k): v for k, v in rates.items()}, "p2q": {}, "control": {}}
    p2q_labels = labels[pairs["p2q"][0]]
    for (m, lab) in TAGS:
        before, after = preds[m, lab, "p2q"]
        result["p2q"][f"{m}/{lab}"] = {
            src: {"n": int((p2q_labels == src).sum()),
                  "before": np.bincount(before[p2q_labels == src], minlength=n).tolist(),
                  "after": np.bincount(after[p2q_labels == src], minlength=n).tolist()}
            for src in ("SQLInjection", "Normal")}
        for name in (f"control_q2p_{FORMS[0]}", f"control_q2p_{FORMS[1]}", "control_p2q"):
            result["control"][f"{m}/{lab}/{name}"] = flip_rates(*preds[m, lab, name], fold[pairs[name][0]], normal, n)
    seed_output(seed).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--count", action="store_true")
    group.add_argument("--analyze", action="store_true")
    group.add_argument("--summary", action="store_true")
    parser.add_argument("--seed", type=int, default=42, choices=SEEDS)
    args = parser.parse_args()
    if args.summary:
        out = summarize({s: json.loads(seed_output(s).read_text(encoding="utf-8")) for s in SEEDS})
        OUTPUT.with_name(f"{OUTPUT.stem}_seeds.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(out, ensure_ascii=False, indent=1))
    elif args.count:
        texts, y, classes = CV.load_text_pool("srbh_4class", "raw", exclude_test=True)
        pairs = build_pairs(texts, np.asarray(classes)[y])
        print(json.dumps(check_pairs(texts, pairs), ensure_ascii=False, indent=1))
        for name, (idx, moved) in pairs.items():
            print(name, "|", texts[idx[0]][:130].replace("\n", "\\n"), "=>", moved[0][:130].replace("\n", "\\n"))
    else:
        result = analyze(args.seed)
        print(json.dumps(result["verdict"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
