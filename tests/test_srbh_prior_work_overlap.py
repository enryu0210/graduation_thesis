import pandas as pd

from src.analysis.srbh_prior_work_overlap import published_overlap, raw_overlap


def test_xwad_index_is_one_based_and_partitions_zero_based():
    partitions = pd.DataFrame({"raw_row": [5, 7], "label": ["SQL Injection", "Normal"], "partition": ["train", "test"]})
    out = published_overlap(pd.Series([4, 5]), pd.Series([5, 9]), partitions)
    assert out["xwad_changed_ours"] == 1  # 1부터 센 5번 = 0부터 센 4번
    assert out["scsecmhad_final_ours_by_label"] == {"SQL Injection": 1}


def test_raw_overlap_separates_path_from_query():
    raw = pd.DataFrame({
        "request_http_method": "GET", "request_body": "",
        "request_http_request": ["/a%26cat+x", "/a?q=%26cat+x", "/a?ver=4.9", "/a;cat x"],
        "000 - Normal": ["1", "1", "0", "0"], "66 - SQL Injection": ["0", "0", "1", "1"],
        "88 - OS Command Injection": "0", "248 - Command Injection": "0"})
    out = raw_overlap(pd.Series([0, 3]), raw, lambda t: "OS command" if "cat" in t else None)
    assert (out["ours_normal"], out["ours_sqli"]) == (1, 1)
    assert out["scsecmhad_removed_by_type"] == {"OS command": 2} and out["scsecmhad_os_command_in_path"] == 1
    assert out["label_checks"]["ver_param"] == {"rows": 1, "sqli": 1, "cmdi": 0, "both": 0, "normal": 0}
