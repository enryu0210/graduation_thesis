"""X5-a — 다른 운영 서버의 CRS 기록에서 명령 주입 규칙(932xxx)이 어느 위치에서 걸렸는지 센다.

자료: Lucz·Forstner 2025, Zenodo 17178461 owasp.zip (CC BY 4.0). 규칙에 걸린 요청만 있고 URL 이
익명화돼 있어 **라벨 누락률은 잴 수 없다**. 판정 기준은 docs/paper_revision/03_prereg_v2.md §X5-a.

실행: python -I src/analysis/crs_log_position_audit.py data/raw/lucz2025_owasp/owasp.zip
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.data.srbh_track import CMD_PATTERN, _decode  # noqa: E402

MD5 = "95b7a8237abc163d8ca31e49f7318efd"
OUTPUT = PROJECT_ROOT / "experiments/results/crs_log_position_audit.json"
MIN_N, MAX_RCE_SHARE = 30, 0.05
SECTION = re.compile(r"^--([0-9a-f]+)-([A-Z])--\s*$")
RULE_ID = re.compile(r'\[id "(\d+)"\]')
# 인자 이름에 [ ] 가 들어가고(ARGS:a[0]), 패턴 글자에도 " at " 이 있을 수 있어 마지막 것을 잡는다.
VARIABLE = re.compile(r".* at ([A-Z_]{3,})(?::.*?)?\. \[file ")
# REQUEST_URI·REQUEST_LINE 은 경로와 쿼리를 함께 담으므로 순수 경로와 나눠 센다.
PATH_VARS = {"REQUEST_FILENAME", "REQUEST_BASENAME", "PATH_INFO"}
WHOLE_URI_VARS = {"REQUEST_URI", "REQUEST_URI_RAW", "REQUEST_LINE"}


def location(variable: str | None) -> str:
    if variable is None:
        return "unknown"
    if variable in PATH_VARS:
        return "path"
    if variable in WHOLE_URI_VARS:
        return "whole_uri"
    if variable.startswith("ARGS") or variable in {"QUERY_STRING", "REQUEST_BODY", "XML", "FILES", "FILES_NAMES"}:
        return "args_or_body"
    return "cookie" if variable.startswith("REQUEST_COOKIES") else "header" if variable.startswith("REQUEST_HEADERS") else "other"


def requests(lines):
    """감사 로그 → (요청 줄, [(규칙 id, 매칭 변수)]). Apache-Error 줄은 Message 의 되풀이라 세지 않는다."""
    section, request_line, hits = "", "", []
    for line in lines:
        mark = SECTION.match(line)
        if mark:
            section = mark[2]
            if section == "A":
                request_line, hits = "", []
            elif section == "Z":
                yield request_line, hits
        elif section == "B" and not request_line:
            request_line = line.strip()
        elif section == "H" and line.startswith("Message: "):
            rule = RULE_ID.search(line)
            if rule and "Execution error" not in line:   # PCRE 한도 초과는 적중이 아니라 실행 실패다
                variable = VARIABLE.search(line)
                hits.append((rule[1], variable[1] if variable else None))


def summarize(records) -> dict:
    n, by_family, rce_vars, rce_rules = 0, defaultdict(Counter), Counter(), Counter()
    path_cmd, path_cmd_families, examples = 0, Counter(), []
    for request_line, hits in records:
        n += 1
        for rule, variable in hits:
            by_family[rule[:3]][location(variable)] += 1
            if rule.startswith("932"):
                rce_vars[variable or "unknown"] += 1
                rce_rules[rule] += 1
        parts = request_line.split(" ")
        path = " ".join(parts[1:-1] if len(parts) > 2 else parts[1:]).partition("?")[0]
        if CMD_PATTERN.search(_decode(path)):
            path_cmd += 1
            path_cmd_families.update({rule[:3] for rule, _ in hits})
            if len(examples) < 10:
                examples.append(path[:200])
    rce = by_family["932"]
    total, in_path = sum(rce.values()), rce["path"]
    a1 = "판단 불가" if total < MIN_N else "같은 검사 범위가 보인다" if in_path == 0 else "경로 적중 있음"
    share = path_cmd_families["932"] / path_cmd if path_cmd else None
    a2 = ("판단 불가" if path_cmd < MIN_N else "명령 주입이 아닌 이름으로 기록된다" if share <= MAX_RCE_SHARE
          else "명령 주입으로도 기록된다")
    return {"requests": n, "A1": {"verdict": a1, "hits_932": total, "in_path": in_path, "variables": dict(rce_vars),
                                  "rules": dict(rce_rules)},
            "A2": {"verdict": a2, "path_command_requests": path_cmd, "share_932": share,
                   "families": dict(path_cmd_families), "examples": examples},
            "location_by_family": {k: dict(v) for k, v in sorted(by_family.items())}}


def read_zip(path: Path):
    with zipfile.ZipFile(path) as z:   # 디스크에 풀지 않고 스트림으로만 읽는다
        for name in sorted(n for n in z.namelist() if n.endswith("modsec_audit.anon.log")):
            with z.open(name) as f:
                yield from requests(io.TextIOWrapper(f, encoding="utf-8", errors="replace"))


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    archive = Path(sys.argv[1])
    if hashlib.md5(archive.read_bytes()).hexdigest() != MD5:
        raise SystemExit("md5 가 Zenodo 기록과 다르다")
    result = summarize(read_zip(archive))
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
