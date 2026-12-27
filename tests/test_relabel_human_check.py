"""X6 채점: 양식 왕복(수식·제어 문자), 빈 판정 거부, κ, 층 크기로 환산한 재현율."""
import pandas as pd
import pytest
from openpyxl import load_workbook

from src.analysis import relabel_human_check as H


def test_form_round_trip_and_scoring(tmp_path):
    items = pd.DataFrame({"item_id": [2, 1], "text_raw": ["=1-1;cat%20/etc/passwd?q=1\nb\x00", "/ok"]})
    path = tmp_path / "f.xlsx"
    H.write_form(path, items)
    book = load_workbook(path)
    assert book.active["B2"].value == "=1-1;cat /etc/passwd" and book.active["B2"].data_type == "s"
    assert "\\x00" in book.active["C2"].value
    with pytest.raises(ValueError, match="비었거나"):
        H.read_form(path, {1, 2})
    book.active["D2"], book.active["D3"] = "y", "N"
    book.save(path)
    assert H.read_form(path, {1, 2}).to_dict() == {1: "N", 2: "Y"}

    key = pd.DataFrame({"stratum": ["A"] * 10 + ["B1"] * 10 + ["B2"] * 10,
                        "population": [1000] * 10 + [500] * 10 + [5000] * 10})
    votes = pd.Series(["Y"] * 9 + ["N"] + ["Y"] + ["U"] + ["N"] * 8 + ["N"] * 10)
    assert H.agreement(key, votes, votes)["all"]["kappa"] == 1.0
    same = pd.Series(["Y"] * 30)
    assert H.agreement(key, same, same)["all"]["kappa"] is None
    out = H.accuracy(key, votes)
    assert out["precision"]["point"] == 0.9
    assert out["recall_candidates"]["point"] == pytest.approx(900 / 950)               # 1000*0.9, 500*0.1
    assert H.accuracy(key, votes, True)["recall_candidates"]["point"] == pytest.approx(900 / 1000)


def test_llm_votes_reject_duplicates_and_blanks(tmp_path, monkeypatch):
    monkeypatch.setattr(H, "FORM_DIR", tmp_path)
    path = tmp_path / "llm_votes_A.csv"
    path.write_text("item_id,verdict,evidence\n2,n,plain\n1,Y,\"cat, x\"\n", encoding="utf-8")
    assert H.read_llm_votes("A", {1, 2}).to_dict() == {1: "Y", 2: "N"}
    path.write_text("item_id,verdict,evidence\n1,Y,\n1,N,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="두 번"):
        H.read_llm_votes("A", {1})
    path.write_text("item_id,verdict,evidence\n1,,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="비었거나"):
        H.read_llm_votes("A", {1})
