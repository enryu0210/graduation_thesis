"""X1 — SR-BH 요청을 로컬 ModSecurity 2.9.2 + CRS 3.3.0 에 다시 보내 라벨이 빠진 원인을 가른다.

판정 규칙은 docs/paper_revision/03_prereg_v2.md §X1 에 실행 전 고정했다. 재생 서버는 src/analysis/crs_replay/ 에 있고
네트워크를 끊은 컨테이너 안에서만 요청이 오간다.
실행: --static(규칙 검사 대상 표) → --build(표본) → --replay(도커) → --analyze(판정)
산출: docs/audit/crs330_rule_targets.csv(추적) · experiments/results/srbh_crs_replay.json · data/processed/crs_replay/
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote, unquote_to_bytes

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.analysis.srbh_position_audit import label_combo, pattern_hits, split_locations  # noqa: E402
from src.data.download_srbh import FILENAME, RAW_DIR  # noqa: E402
from src.data.profile_srbh import detect_label_columns  # noqa: E402
from src.eval.metrics import wilson_ci  # noqa: E402

IMAGE = "srbh-crs-replay"
CONTEXT = PROJECT_ROOT / "src/analysis/crs_replay"
WORK = PROJECT_ROOT / "data/processed/crs_replay"
RULES_CSV = PROJECT_ROOT / "docs/audit/crs330_rule_targets.csv"
POSTHOC_CSV = PROJECT_ROOT / "docs/audit/x1_path_slash_labels.csv"
RESULT_JSON = PROJECT_ROOT / "experiments/results/srbh_crs_replay.json"
CELLS = [("shell", "path"), ("shell", "query"), ("shell", "body"), ("script", "path"), ("script", "body"),
         ("sql", "path"), ("sql", "query"), ("sql", "body")]
PER_CELL, N_CALIB, SEED = 3000, 10000, 42
SLASHES = ("Off", "NoDecode")
SR_BH_NODES = ("272", "242", "88", "126", "66", "16", "310", "153", "248", "274", "194", "34", "33")
# 보정·판정에 쓰는 공격 라벨. 88 과 248 은 X0 처럼 하나로 본다.
FAMILIES = {"CmdI": {"88", "248"}, "SQLi": {"66"}, "Code": {"242"}, "Traversal": {"126"}}
EXPECTED = {"shell": "CmdI", "script": "Code", "sql": "SQLi"}
HEADERS = [("Host", "host"), ("User-Agent", "user_agent"), ("Referer", "referer"), ("Origin", "origin"),
           ("Cookie", "cookie"), ("Content-Type", "content_type"), ("Accept", "accept"),
           ("Accept-Language", "accept_language"), ("Accept-Encoding", "accept_encoding"),
           ("DNT", "do_not_track"), ("Connection", "connection")]


def parse_rules(text: str) -> list[dict]:
    """규칙 파일에서 (ID, 검사 대상, PL, 라벨). 라벨 = CAPEC 태그 경로에서 SR-BH 라벨에 있는 가장 깊은 노드."""
    rows = []
    for block in re.split(r"\n(?=Sec(?:Rule|Action)\b)", re.sub(r"\\\n\s*", " ", text)):
        rule_id = re.search(r"[\"',\s]id:(\d+)", block)
        if not block.startswith("SecRule") or not rule_id:
            continue
        level = re.search(r"paranoia-level/(\d)", block)
        capec = re.search(r"capec/([\d/]+)", block)
        nodes = [n for n in capec.group(1).split("/") if n in SR_BH_NODES] if capec else []
        phase = re.search(r"phase:(\d)", block)
        rows.append({"rule": rule_id.group(1), "phase": phase.group(1) if phase else "",
                     "pl": int(level.group(1)) if level else 1, "label": nodes[-1] if nodes else "",
                     "targets": block.split(None, 2)[1]})
    return rows


def path_targets(targets: str) -> bool:
    return bool(re.search(r"(?<![!\w])REQUEST_(?:FILENAME|BASENAME|URI|URI_RAW|LINE)\b", targets))


def static_table() -> pd.DataFrame:
    text = subprocess.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "sh", IMAGE, "-c",
                           "cat /crs/rules/*.conf"], check=True, capture_output=True, encoding="utf-8").stdout
    # 파일이 이어 붙는 곳에서 규칙이 합쳐지지 않게 주석·빈 줄을 먼저 지운다.
    text = "\n".join(line for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#"))
    table = pd.DataFrame(parse_rules(text))
    table["sees_path"] = table["targets"].map(path_targets)
    return table


def raw_request(row: dict, uri: str) -> tuple[str, str]:
    lines = [f"{row['request_http_method']} {uri} {row['request_http_protocol']}"]
    lines += [f"{name}: {row['request_' + col]}" for name, col in HEADERS if row["request_" + col]]
    body = row["request_body"]
    if body:
        lines.append(f"Content-Length: {len(body.encode('utf-8'))}")
    return "\r\n".join(lines) + "\r\n\r\n", body


def moved_to_query(uri: str) -> str:
    """경로 문자열을 한 글자도 잃지 않고 쿼리 인자 하나로 옮긴다(반사실). 한 번만 풀어 이중 인코딩은 남긴다."""
    return "/blog/?x=" + quote(unquote_to_bytes(uri.partition("?")[0]), safe="")


def build() -> None:
    raw = pd.read_csv(RAW_DIR / FILENAME, dtype=str, keep_default_na=False, encoding="utf-8")
    request_cols = [c for c in raw.columns if c.startswith("request_")]
    head_cols = ["request_http_method", "request_http_request", "request_http_protocol"]
    # 빈 요청 줄·제어문자가 든 요청은 원래 바이트를 알 수 없어 뺀다.
    sendable = raw[head_cols].ne("").all(axis=1)
    for col in request_cols:
        if col != "request_body":
            sendable &= ~raw[col].isin([v for v in raw[col].unique() if re.search(r"[\x00-\x1f]", v)])
    places, combo = split_locations(raw), label_combo(raw, detect_label_columns(raw))
    hits = pattern_hits(places)
    single = hits.sum(axis=1).eq(1) & sendable
    parts = []
    for pattern, loc in CELLS:
        mask = hits[pattern, loc] & single
        units = pd.DataFrame({"text": places.loc[mask, loc], "combo": combo[mask]}).drop_duplicates()
        parts.append(pd.DataFrame({"row_id": units.sample(min(PER_CELL, len(units)), random_state=SEED).index,
                                   "group": f"{pattern}@{loc}", "units": len(units)}))
    # 설정 선택용 표본에는 판정할 경로 칸의 요청을 넣지 않는다(같은 자료로 고르고 판정하지 않기 위해).
    outside = raw[sendable & ~hits[[(p, "path") for p in ("shell", "script", "sql", "php")]].any(axis=1)]
    unique = outside.drop_duplicates(request_cols)
    parts.append(pd.DataFrame({"row_id": unique.sample(N_CALIB, random_state=SEED).index, "group": "calib",
                               "units": len(unique)}))
    parts.append(parts[0].assign(group="shell@path_moved"))
    plan = pd.concat(parts, ignore_index=True)
    plan["combo"] = combo[plan["row_id"]].to_numpy()
    plan["enc_slash"] = raw["request_http_request"].str.partition("?")[0].str.contains("%2f", case=False)[
        plan["row_id"]].to_numpy()
    for col in ("response_http_status_code", "response_content_length"):
        plan[col] = raw.loc[plan["row_id"], col].to_numpy()
    WORK.mkdir(parents=True, exist_ok=True)
    plan.to_csv(WORK / "plan.csv", index_label="rid", encoding="utf-8")
    with gzip.open(WORK / "requests.jsonl.gz", "wt", encoding="utf-8") as out:
        for rid, (row_id, group) in enumerate(zip(plan["row_id"], plan["group"])):
            row = raw.loc[row_id].to_dict()
            uri = row["request_http_request"]
            head, body = raw_request(row, moved_to_query(uri) if group.endswith("_moved") else uri)
            out.write(json.dumps([rid, head, body]) + "\n")
    print(plan.groupby("group").agg(sampled=("row_id", "size"), units=("units", "first")))


def replay() -> None:
    subprocess.run(["docker", "build", "-q", "-t", IMAGE, str(CONTEXT)], check=True)
    # PL1 직접 실행은 "PL4 실행을 태그로 거르면 PL1 과 같다"는 전제의 확인용이다.
    jobs = [("NoDecode", 4), ("Off", 4), ("Off", 1)]
    running = [subprocess.Popen(["docker", "run", "--rm", "--network", "none", "-e", f"ENCODED_SLASHES={slash}",
                                 "-e", f"PARANOIA={pl}", "-v", f"{WORK}:/data", IMAGE, f"{slash}_pl{pl}"])
               for slash, pl in jobs]
    if any([job.wait() for job in running]):
        raise RuntimeError("재생 컨테이너가 실패했습니다.")


def families(nodes) -> frozenset:
    nodes = set(nodes)  # 제너레이터가 첫 묶음에서 소진되지 않게 먼저 모은다
    return frozenset(name for name, members in FAMILIES.items() if members & nodes)


def load(slash: str, run_pl: int, plan: pd.DataFrame) -> pd.DataFrame:
    got = pd.read_csv(WORK / f"{slash}_pl{run_pl}.csv.gz", dtype=str, keep_default_na=False)
    got["rid"] = got["rid"].astype(int)
    frame = plan.join(got.set_index("rid"))
    if frame["rules"].isna().any():
        raise ValueError(f"{slash}: 재생 결과가 빠진 요청이 있습니다.")
    return frame


def replay_families(frame: pd.DataFrame, rules: pd.DataFrame, pl: int) -> pd.Series:
    label = {r: n for r, n, level in zip(rules["rule"], rules["label"], rules["pl"]) if n and level <= pl}
    cache = {t: families(label[r] for r in t.split() if r in label) for t in frame["rules"].unique()}
    return frame["rules"].map(cache)


def rate(mask: pd.Series) -> dict:
    ci = wilson_ci(int(mask.sum()), len(mask))
    return {"k": int(mask.sum()), "n": len(mask), "share": ci["point"], "lo": ci["lo"], "hi": ci["hi"]}


def analyze() -> None:
    rules = pd.read_csv(RULES_CSV, dtype={"rule": str, "label": str}, keep_default_na=False)
    plan = pd.read_csv(WORK / "plan.csv", index_col="rid", dtype={"combo": str}, keep_default_na=False)
    origin = plan["combo"].map(lambda c: families(c.split("+")))
    frames = {slash: load(slash, 4, plan) for slash in SLASHES}
    ran2 = {s: f["rules"].str.contains("9900002") for s, f in frames.items()}
    predicted = {(s, pl): replay_families(frames[s], rules, pl) for s in SLASHES for pl in (1, 2, 3, 4)}
    direct = replay_families(load("Off", 1, plan), rules, 1)

    calib = plan["group"].eq("calib")
    agreement = {f"{s}/PL{pl}": float((p[calib] == origin[calib]).mean()) for (s, pl), p in predicted.items()}
    best = max(agreement, key=agreement.get)
    slash, pl = best.split("/PL")[0], int(best[-1])

    def has(series, name):
        return series.map(lambda f: name in f)

    cells = []
    for (s, level), pred in predicted.items():
        for group in plan["group"].unique():
            if group == "calib":
                continue
            m, name = plan["group"].eq(group), EXPECTED[group.split("@")[0]]
            cells.append({"slash": s, "pl": level, "group": group, "units": int(plan.loc[m, "units"].iloc[0]),
                          **rate(has(pred[m], name)), "origin_share": float(has(origin[m], name).mean()),
                          "phase2_share": float(ran2[s][m].mean()),
                          "agree_expected": float((has(pred[m], name) == has(origin[m], name)).mean()),
                          "agree_all": float((pred[m] == origin[m]).mean())})
    cell = pd.DataFrame(cells)
    pick = lambda s, level, g: cell[cell["slash"].eq(s) & cell["pl"].eq(level) & cell["group"].eq(g)].iloc[0]  # noqa: E731

    def h1(s, level):
        return bool(pick(s, level, "shell@path")["hi"] <= 0.05 and pick(s, level, "shell@query")["lo"] >= 0.80
                    and pick(s, level, "shell@body")["lo"] >= 0.80)

    shell = plan["group"].eq("shell@path")
    only = shell & plan["combo"].str.split("+").map(lambda c: ("66" in c) != ("000" in c))
    split = {}
    for (s, level), pred in predicted.items():
        is_sql, hit = plan.loc[only, "combo"].str.contains("66"), has(pred[only], "SQLi")
        split[f"{s}/PL{level}"] = {"sensitivity": float(hit[is_sql].mean()), "specificity": float((~hit[~is_sql]).mean()),
                                   "n_sqli": int(is_sql.sum()), "n_normal": int((~is_sql).sum())}
    script_missing = plan["group"].eq("script@path") & ~has(origin, "Code")
    not_run = rate(~ran2["Off"][script_missing])
    fires = rate(has(predicted["NoDecode", 1][script_missing], "Code"))
    silent = rate(~has(predicted[slash, pl][script_missing], "Code") & ran2[slash][script_missing])
    top = {f"{s}|{g}": pd.Series(" ".join(frames[s].loc[plan["group"].eq(g), "rules"]).split()).value_counts().head(12).to_dict()
           for s in SLASHES for g in plan["group"].unique()}
    path_rows = plan[plan["group"].isin(["shell@path", "script@path", "sql@path"])]
    result = {
        "calibration": agreement, "selected": best,
        "pl1_filter_equals_direct": float((direct == predicted["Off", 1]).mean()),
        "status": {s: f["status"].value_counts().to_dict() for s, f in frames.items()},
        "not_logged": {s: int(f["logged"].eq("0").sum()) for s, f in frames.items()},
        "pcre_limit": {s: int(f["rules"].str.contains("pcre_limit").sum()) for s, f in frames.items()},
        "H1": {"selected": h1(slash, pl), "all": {f"{s}/PL{level}": h1(s, level) for s, level in predicted}},
        "H2_moved": {f"{s}/PL{level}": rate(has(p[plan["group"].eq("shell@path_moved")], "CmdI"))
                     for (s, level), p in predicted.items()},
        "H3": split,
        "H4": {"off_phase2_not_run": not_run, "nodecode_pl1_fires": fires, "selected_ran_but_silent": silent},
        "origin_response": {f"enc_slash={k}": {"n": len(g), "status": g["response_http_status_code"].value_counts().head(5).to_dict(),
                                               "length": g["response_content_length"].value_counts().head(5).to_dict()}
                            for k, g in path_rows.groupby("enc_slash")},
        "label_by_enc_slash": {f"{g}|enc_slash={e}": sub["combo"].value_counts().head(5).to_dict()
                               for (g, e), sub in path_rows.groupby(["group", "enc_slash"])},
        "top_rules": top, "cells": cells}
    RESULT_JSON.parent.mkdir(parents=True, exist_ok=True)
    RESULT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    pd.set_option("display.width", 250, "display.max_columns", 20, "display.max_rows", 100)
    print(cell.round(3).to_string())
    print(json.dumps({k: v for k, v in result.items() if k != "cells"}, ensure_ascii=False, indent=1, default=float))


def posthoc() -> None:
    """사후 탐색(판정 아님): 재생으로 설명되지 않은 SQLi/Normal 갈림을 원본 전체에서 경로의 %2F 유무로 나눠 센다."""
    raw = pd.read_csv(RAW_DIR / FILENAME, dtype=str, keep_default_na=False, encoding="utf-8")
    places, combo = split_locations(raw), label_combo(raw, detect_label_columns(raw))
    hits, path = pattern_hits(places), places["path"]
    single = hits.sum(axis=1).eq(1)
    slash = raw["request_http_request"].str.partition("?")[0].str.contains("%2f", case=False)
    groups = {
        "shell@path": hits["shell", "path"] & single, "sql@path": hits["sql", "path"] & single,
        "script@path": hits["script", "path"] & single,
        "traversal@path (no shell)": path.str.contains(r"\.\.[\\/]") & ~hits["shell", "path"],
        # 네 패턴에 안 걸리는 요청에서도 같은 갈림이 보이는지 확인하려고 문장 부호만으로 넓게 잡은 묶음.
        "special char@path": path.str.contains(r"[^\w\s./%~+-]"), "all rows": path.notna()}
    rows = [{"group": name, "path_has_%2F": has_slash, "rows": len(sub), "SQLi_66": int(sub.str.contains("66").sum()),
             "Normal_000": int(sub.str.contains("000").sum()), "Traversal_126": int(sub.str.contains("126").sum()),
             "status_404": int(raw.loc[sub.index, "response_http_status_code"].eq("404").sum()),
             "top_labels": "; ".join(f"{k}={v}" for k, v in sub.value_counts().head(5).items())}
            for name, mask in groups.items() for has_slash in (False, True)
            for sub in [combo[mask & slash.eq(has_slash)]]]
    table = pd.DataFrame(rows)
    table.to_csv(POSTHOC_CSV, index=False, encoding="utf-8", lineterminator="\n")
    print(table.to_string())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for step in ("static", "build", "replay", "analyze", "posthoc"):
        parser.add_argument(f"--{step}", action="store_true")
    args = parser.parse_args()
    if args.static:
        subprocess.run(["docker", "build", "-q", "-t", IMAGE, str(CONTEXT)], check=True)
        table = static_table()
        RULES_CSV.parent.mkdir(parents=True, exist_ok=True)
        table.to_csv(RULES_CSV, index=False, encoding="utf-8", lineterminator="\n")
        print(table[table["label"].ne("")].groupby(["label", "sees_path", "pl"]).size().unstack(fill_value=0))
        print(table[table["label"].isin(["88", "248", "242", "66"]) & table["sees_path"]].to_string())
    if args.build:
        build()
    if args.replay:
        replay()
    if args.analyze:
        analyze()
    if args.posthoc:
        posthoc()


if __name__ == "__main__":
    main()
