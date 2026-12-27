"""X1 재생 도구: 규칙 파싱과 반사실 요청이 틀리면 원인 판정 전체가 틀어진다."""
from src.analysis.srbh_crs_replay import families, moved_to_query, parse_rules, path_targets

RULES = r'''
SecRule REQUEST_COOKIES|ARGS "@rx x" \
    "id:932100,\
    phase:2,\
    tag:'paranoia-level/1',\
    tag:'capec/1000/152/248/88'"
SecRule REQUEST_BASENAME "@detectSQLi" \
    "id:942101,\
    phase:2,\
    tag:'capec/1000/152/248/66',\
    tag:'paranoia-level/3'"
'''


def test_rules_keep_level_target_and_deepest_label():
    first, second = parse_rules(RULES)
    assert (first["rule"], first["pl"], first["label"], first["phase"]) == ("932100", 1, "88", "2")
    assert (second["rule"], second["pl"], second["label"]) == ("942101", 3, "66")
    assert not path_targets(first["targets"]) and path_targets(second["targets"])
    assert not path_targets("ARGS|!REQUEST_FILENAME")


def test_moved_payload_stays_one_argument_and_keeps_double_encoding():
    assert moved_to_query("/a%26cat%20%2Fetc?b=1") == "/blog/?x=%2Fa%26cat%20%2Fetc"
    assert moved_to_query("/a%2527") == "/blog/?x=%2Fa%2527"


def test_command_labels_share_one_family():
    assert families(["88"]) == families(["248"]) == {"CmdI"}
    assert families(["000", "272"]) == frozenset()


def test_families_accept_a_generator():
    # 제너레이터를 넘기면 첫 묶음(CmdI)만 채워지던 오류의 재발 방지
    assert families(n for n in ["66", "242"]) == {"SQLi", "Code"}
