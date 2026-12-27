"""선행 SR-BH 정제 작업이 우리 보정 행(경로 셸 명령 → CmdI)을 어디까지 이미 다뤘는지 행 단위로 센다.

판정 규칙이 없는 기술 통계다(docs/15 §8 의 "미실시" 항목). 비교 대상은 공개 저장소 두 곳의 복제본이다.
  - X-WAD(github.com/mattebit/x-wad, 5b0ca0e): 정상 → 이상으로 바꾼 행 번호 목록
  - SC-SecMHAD(github.com/ephraimabotsi/SC-SecMHAD-preprocessing, 431e29d): 정상 행 필터 코드와 최종 분할 목록
실행: python src/analysis/srbh_prior_work_overlap.py --xwad <복제본> --scsecmhad <복제본> [--raw <원본 CSV>]
      --raw 를 주면 data_capec_multilabel.csv 로 필터를 우리 행에 직접 돌린다.
산출: docs/audit/srbh_prior_work_overlap.json
"""
from __future__ import annotations

import argparse
import json
import runpy
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.data.srbh_track import CMD_PATTERN, _decode  # noqa: E402

RELABEL_CSV = PROJECT_ROOT / "docs/audit/srbh_path_cmdi_relabel.csv"
OUT_JSON = PROJECT_ROOT / "docs/audit/srbh_prior_work_overlap.json"


def published_overlap(ours: pd.Series, xwad_index: pd.Series, partitions: pd.DataFrame) -> dict:
    """행 번호 목록만으로 셀 수 있는 겹침. X-WAD 번호는 1부터, 우리와 SC-SecMHAD 는 0부터 센다."""
    fixed = set(xwad_index - 1)
    kept = partitions[partitions["raw_row"].isin(set(ours))]
    return {
        "ours": len(ours),
        "xwad_changed_total": len(fixed),
        "xwad_changed_ours": int(ours.isin(fixed).sum()),
        "scsecmhad_final_total": len(partitions),
        "scsecmhad_final_ours_by_label": {k: int(v) for k, v in kept["label"].value_counts().items()},
        "scsecmhad_final_ours_by_partition": {
            f"{label}/{part}": int(n) for (label, part), n in kept.groupby(["label", "partition"]).size().items()},
    }


def raw_overlap(ours: pd.Series, raw: pd.DataFrame, payload_type) -> dict:
    """SC-SecMHAD S2 문자열을 만들어 S5 필터를 우리 행과 고유 Normal 전체에 돌린다."""
    text = raw["request_http_method"] + " " + raw["request_http_request"]
    body = raw["request_body"].str.strip()
    text = text.where(body.eq(""), text + " " + body)
    normal, sqli = raw["000 - Normal"].eq("1"), raw["66 - SQL Injection"].eq("1")

    out = {}
    for name, mask in (("normal", normal), ("sqli", sqli)):
        rows = ours[ours.map(mask)]
        types = text.loc[rows].map(payload_type)
        out[f"ours_{name}"] = len(rows)
        out[f"ours_{name}_filter_match"] = {str(k): int(v) for k, v in types.value_counts(dropna=False).items()}

    # 공개된 22,746건(OS 명령)을 먼저 재현하고, 그 명령이 경로에 있었는지 센다.
    unique = raw.loc[normal].assign(text=text[normal]).drop_duplicates("text")
    unique["type"] = unique["text"].map(payload_type)
    removed = unique[unique["type"].eq("OS command")]
    in_path = removed["request_http_request"].str.partition("?")[0].map(payload_type).eq("OS command")
    out["scsecmhad_removed_by_type"] = {k: int(v) for k, v in unique["type"].value_counts().items()}
    out["scsecmhad_os_command_in_path"] = int(in_path.sum())

    # Cujba 외(Appl. Sci. 2026) §7.7 의 두 서술을 원본에서 확인한다.
    uri = raw["request_http_request"]
    path, query = uri.str.partition("?")[0].map(_decode), uri.str.partition("?")[2].map(_decode)
    cmdi = raw["88 - OS Command Injection"].eq("1") | raw["248 - Command Injection"].eq("1")
    checks = {
        "ver_param": query.str.contains(r"(?:^|&)ver=", regex=True),
        "sleep_in_path": path.str.contains("sleep", case=False),
        "sleep_in_query": query.str.contains("sleep", case=False),
        "sleep_in_body": raw["request_body"].map(_decode).str.contains("sleep", case=False),
        "shell_in_path": path.map(lambda t: bool(CMD_PATTERN.search(t))),
    }
    out["label_checks"] = {k: {"rows": int(m.sum()), "sqli": int((m & sqli).sum()), "cmdi": int((m & cmdi).sum()),
                               "both": int((m & sqli & cmdi).sum()), "normal": int((m & normal).sum())}
                           for k, m in checks.items()}
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--xwad", type=Path, required=True)
    parser.add_argument("--scsecmhad", type=Path, required=True)
    parser.add_argument("--raw", type=Path)
    args = parser.parse_args()

    ours = pd.read_csv(RELABEL_CSV)["row_id"]
    result = published_overlap(
        ours, pd.read_csv(args.xwad / "experiments/srbh2020/mislabeled_indexes.csv")["original_index"],
        pd.read_csv(args.scsecmhad / "data/partitions/partition_ids.csv"))
    if args.raw:
        payload_type = runpy.run_path(str(args.scsecmhad / "src/srbh_prep/filtering.py"))["payload_type"]
        raw = pd.read_csv(args.raw, dtype=str, keep_default_na=False, encoding="utf-8")
        result["raw"] = raw_overlap(ours, raw, payload_type)
    elif OUT_JSON.exists():
        # 원본 없이 다시 돌려도 앞서 잰 원본 기준 값을 지우지 않는다.
        previous = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        if "raw" in previous:
            result["raw"] = previous["raw"]
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
