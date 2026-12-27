"""X0 — SR-BH 라벨이 공격 내용이 아니라 주입 위치를 따라가는 칸을 전수로 찾는다.

규칙은 docs/paper_revision/03_prereg_v2.md §X0 에 실행 전 고정했다. 4클래스 트랙은 E1-a 감사가 공격 흔적이
있는 Normal 을 이미 지웠으므로(그 칸이 인위적으로 빈다) 원본 다중 라벨 CSV 를 직접 센다.
실행: python src/analysis/srbh_position_audit.py
산출: docs/audit/srbh_position_label_table.csv(추적) · experiments/results/srbh_position_audit.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.data.audit_srbh_labels import SIGNATURES_V1  # noqa: E402
from src.data.download_srbh import FILENAME, RAW_DIR  # noqa: E402
from src.data.profile_srbh import detect_label_columns  # noqa: E402
from src.data.srbh_track import CMD_PATTERN, _decode  # noqa: E402
from src.eval.metrics import wilson_ci  # noqa: E402

TABLE_CSV = PROJECT_ROOT / "docs/audit/srbh_position_label_table.csv"
RESULT_JSON = PROJECT_ROOT / "experiments/results/srbh_position_audit.json"
TAIL_CSV = PROJECT_ROOT / "docs/audit/srbh_tail_label_audit.csv"

# comment_terminator 는 SSI 주입도 SQL 로 잡는다고 이미 확인돼(docs/13 §2.6.1) 뺀다.
_SQL = "|".join(f"(?:{spec['pattern']})" for name, spec in SIGNATURES_V1.items()
                if spec["class"] == "SQLi" and name != "comment_terminator")
# 패턴 이름 → (정규식, 그 공격이면 켜져 있어야 할 CAPEC 라벨)
PATTERNS = {
    "sql": (re.compile(_SQL, re.I), ("66",)),
    "shell": (CMD_PATTERN, ("88", "248")),
    "php": (re.compile(SIGNATURES_V1["php_code"]["pattern"], re.I), ("242",)),
    "script": (re.compile(SIGNATURES_V1["script_tag"]["pattern"], re.I), ("242",)),
}
LOCATIONS = ("path", "query", "body", "cookie", "user_agent", "referer")
MIN_UNITS, LOW_MAX, HIGH_MIN = 50, 0.10, 0.50


def split_locations(raw: pd.DataFrame) -> pd.DataFrame:
    """요청을 여섯 주입 위치로 나눈다. '?' 는 디코딩 전에 찾아야 %3F 를 쿼리 시작으로 오해하지 않는다."""
    uri = raw["request_http_request"].str.partition("?")
    parts = {"path": uri[0], "query": uri[2], **{
        loc: raw[f"request_{loc}"] for loc in LOCATIONS[2:]}}
    return pd.DataFrame({loc: text.map({t: _decode(t) for t in text.unique()}) for loc, text in parts.items()})


def pattern_hits(places: pd.DataFrame) -> pd.DataFrame:
    """(패턴, 위치) 24칸의 적중 여부. 반복 문자열이 많아 고유 문자열만 검색한다."""
    hits = {}
    for loc in LOCATIONS:
        unique = places[loc].unique()
        for name, (pattern, _) in PATTERNS.items():
            matched = {t for t in unique if pattern.search(t)}
            hits[name, loc] = places[loc].isin(matched)
    return pd.DataFrame(hits)


def label_combo(raw: pd.DataFrame, labels: list[str]) -> pd.Series:
    combo = pd.Series("", index=raw.index)
    for column in labels:
        combo += np.where(raw[column].eq("1"), column.split(" - ")[0] + "+", "")
    return combo.str.rstrip("+").replace("", "none")


def cell_table(places: pd.DataFrame, hits: pd.DataFrame, combo: pd.Series, single_only: bool) -> pd.DataFrame:
    """칸마다 기대 라벨이 켜진 비율. 고유 단위 = (그 위치의 디코딩 문자열, 라벨 조합)."""
    # 두 칸 이상에 걸린 요청은 어느 흔적이 라벨을 만들었는지 가를 수 없어 판정에서 뺀다.
    eligible = hits.sum(axis=1).eq(1) if single_only else pd.Series(True, index=hits.index)
    rows = []
    for name, (_, expected) in PATTERNS.items():
        for loc in LOCATIONS:
            mask = hits[name, loc] & eligible
            units = pd.DataFrame({"text": places.loc[mask, loc], "combo": combo[mask]})
            unique = units.drop_duplicates()
            has = lambda s: s.map(lambda c: bool(set(c.split("+")) & set(expected)))  # noqa: E731
            k = int(has(unique["combo"]).sum())
            ci = wilson_ci(k, len(unique))
            rows.append({"pattern": name, "location": loc, "expected": "|".join(expected), "rows": int(mask.sum()),
                         "rows_expected": int(has(units["combo"]).sum()), "units": len(unique), "units_expected": k,
                         "share": ci["point"], "lo": ci["lo"], "hi": ci["hi"],
                         "units_normal": int(unique["combo"].map(lambda c: "000" in c.split("+")).sum()),
                         "top_labels": "; ".join(f"{c}={n}" for c, n in unique["combo"].value_counts().head(5).items())})
    return pd.DataFrame(rows)


def flag_cells(table: pd.DataFrame) -> pd.DataFrame:
    """prereg §X0: 상한이 낮고 같은 패턴의 대조 위치가 있을 때만 '쏠림'(위치 의존)이라 부른다."""
    judged = table["units"].ge(MIN_UNITS)
    low = judged & table["hi"].fillna(1.0).astype(float).le(LOW_MAX)
    high = judged & table["lo"].fillna(0.0).astype(float).ge(HIGH_MIN)
    contrast = high.groupby(table["pattern"]).transform("any")
    flag = np.select([~judged, low & contrast, low, high], ["too_few", "skewed", "never_labeled", "contrast"], "mixed")
    return table.assign(flag=flag)


def verdict(table: pd.DataFrame) -> str:
    skewed = table[table["flag"].eq("skewed")]
    if skewed["pattern"].nunique() >= 2:
        return "체계적 라벨 편향"
    return {0: "재현 안 됨", 1: "사례 보고"}.get(len(skewed), "한 공격 종류의 위치 편향")


def main() -> None:
    raw = pd.read_csv(RAW_DIR / FILENAME, dtype=str, keep_default_na=False, encoding="utf-8")
    labels = detect_label_columns(raw)
    places, combo = split_locations(raw), label_combo(raw, labels)
    hits = pattern_hits(places)
    single, every = flag_cells(cell_table(places, hits, combo, True)), cell_table(places, hits, combo, False)

    # 단독 적중 Normal 이 쏠림 칸에 얼마나 몰려 있나(스캐너 탐침이 위치로 설명되는가)
    skewed = single[single["flag"].eq("skewed")]
    normal_total, normal_skewed = int(single["units_normal"].sum()), int(skewed["units_normal"].sum())
    share = normal_skewed / normal_total if normal_total else None
    explained = ("판정 불가" if share is None else "대부분 설명" if share >= 0.8
                 else "설명 못 함" if share <= 0.2 else "부분 설명")

    # 꼬리 감사 행은 F2 원문만 있어 헤더 위치는 볼 수 없다.
    tail = pd.read_csv(TAIL_CSV, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    tail = tail[tail["label"].eq("Normal") & tail["judgment"].isin(["wrong", "doubtful"])]
    uri_body = tail["text"].str.partition("\n")
    tail_raw = pd.DataFrame({"request_http_request": uri_body[0], "request_body": uri_body[2],
                             **{f"request_{loc}": "" for loc in LOCATIONS[3:]}}, index=tail.index)
    tail_hits = pattern_hits(split_locations(tail_raw))
    cells = list(zip(skewed["pattern"], skewed["location"]))
    tail_stat = {"rows": len(tail), "any_pattern": int(tail_hits.any(axis=1).sum()),
                 "in_skewed_cell": int(tail_hits[cells].any(axis=1).sum()) if cells else 0}

    TABLE_CSV.parent.mkdir(parents=True, exist_ok=True)
    pd.concat([single.assign(scope="single"), every.assign(scope="all", flag="")]).to_csv(
        TABLE_CSV, index=False, encoding="utf-8")
    result = {"n_raw": len(raw), "single_hit_rows": int(hits.sum(axis=1).eq(1).sum()),
              "any_hit_rows": int(hits.any(axis=1).sum()), "verdict": verdict(single),
              "skewed_cells": [f"{p}@{loc}" for p, loc in cells],
              "normal_probe": {"units": normal_total, "in_skewed": normal_skewed, "share": share, "verdict": explained},
              "tail_audit_normal": tail_stat, "cells": single.to_dict("records")}
    RESULT_JSON.parent.mkdir(parents=True, exist_ok=True)
    RESULT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    pd.set_option("display.width", 250, "display.max_columns", 20, "display.max_colwidth", 90)
    print(single.round(3).to_string()); print(every.round(3).to_string())
    print(json.dumps({k: v for k, v in result.items() if k != "cells"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
