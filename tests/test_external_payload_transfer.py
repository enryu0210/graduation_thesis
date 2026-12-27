"""X5-b: 페이로드 거르기·위치 배치·판정이 사전 규칙대로인지 확인한다."""
import numpy as np

from src.data.srbh_track import _decode
from src.eval.external_payload_transfer import place, select_payloads, verdict


def test_payload_already_in_srbh_is_not_external():
    kept, counts = select_payloads([";cat /etc/passwd", ";id", "", ";uname -a", ";uname -a"],
                                   ["/a?x=%3Bcat%20/etc/passwd\n"])
    assert kept == [";uname -a"]
    assert (counts["too_short"], counts["in_srbh"]) == (1, 1)


def test_payload_moves_only_position():
    out = place("/blog/?p=1&q=2\nbody", 0, ";cat /etc/passwd&x")
    uris = {k: v.split("\n")[0] for k, v in out.items()}
    assert _decode(uris["query"]) == "/blog/?p=;cat /etc/passwd&x&q=2"
    for form in ("slash", "encoded"):
        path, _, query = uris[form].partition("?")
        assert _decode(path) == "/blog/;cat /etc/passwd&x" and query == "q=2"
    assert "%2F" in uris["encoded"] and "%2F" not in uris["slash"]


def test_verdict_thresholds():
    low, high = np.full(30, 0.1), np.full(30, 0.9)
    rates = {(m, lab, w): (high if lab == "corrected" or w == "query" else low)
             for m in ("charcnn", "distilbert") for lab in ("original", "corrected") for w in ("query", "slash", "encoded")}
    rates["distilbert", "corrected", "slash"] = low + 0.1   # 10%p 이득은 20%p 문턱 미달
    rates["distilbert", "corrected", "query"] = high - 0.2  # 쿼리 탐지를 잃은 경우
    v = verdict(rates)
    assert [r["pass"] for r in v["T1_path_gain"].values()] == [True, True, False, True]
    assert [r["pass"] for r in v["T2_query_kept"].values()] == [True, False]
