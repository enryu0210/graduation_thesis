"""X5-a: 감사 로그 파싱이 경로·인자를 구분하고 되풀이 줄을 세지 않는지 확인한다."""
from src.analysis.crs_log_position_audit import requests, summarize

LOG = '''--aa-A--
[t] x
--aa-B--
GET /a/;cat%20/etc/passwd?x=1 HTTP/1.1
Host: h
--aa-H--
Message: Warning. Matched phrase "x" at REQUEST_FILENAME. [file "f"] [id "930120"]
Message: Warning. Pattern match "y at Z" at ARGS:a[0][b]. [file "f"] [id "932150"]
Message: Rule 1 [id "932150"][file "f"] - Execution error - PCRE limits exceeded (-8): (null).
Apache-Error: [client 1] ModSecurity: Warning. Pattern match "y" at ARGS:a.b. [file "f"] [id "932150"]
--aa-Z--
--bb-A--
--bb-B--
GET /ok?x=;cat%20/etc/passwd HTTP/1.1
--bb-H--
Message: Access denied with code 403. Operator GE matched 5 at TX:anomaly_score. [file "f"] [id "949110"]
--bb-Z--
'''.splitlines(keepends=True)


def test_position_and_no_double_count():
    r = summarize(requests(LOG))
    assert r["requests"] == 2
    assert r["location_by_family"]["932"] == {"args_or_body": 1}
    assert r["location_by_family"]["930"] == {"path": 1}
    assert r["A2"]["path_command_requests"] == 1          # 쿼리의 명령은 세지 않는다
    assert r["A1"]["verdict"] == r["A2"]["verdict"] == "판단 불가"
