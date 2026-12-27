"""X6 — 경로 명령 보정 규칙을 두 사람이 눈가림으로 판정하기 위한 표본·양식·채점.

규칙은 docs/paper_revision/03_prereg_v2.md §X6 에 판정 전 고정했다. 판정 칸은 사람만 채운다.
  표본·양식: python src/analysis/relabel_human_check.py --sample
  1차 채점 : python src/analysis/relabel_human_check.py --score        (κ 와 합의할 항목 목록 xlsx)
  최종 채점: python src/analysis/relabel_human_check.py --score --consensus   (정밀도·재현율)
LLM 판정(§X6 변경)은 사람 양식을 건드리지 않고 llm_votes_{A,B,C}.csv 를 읽는다: --score --llm [--consensus]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation
from sklearn.metrics import cohen_kappa_score

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for _path in (PROJECT_ROOT, PROJECT_ROOT / "src/models"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
from src.data.srbh_track import RELABEL_FROM, _decode, path_cmdi_mask  # noqa: E402
from src.eval.metrics import wilson_ci  # noqa: E402

FORM_DIR = PROJECT_ROOT / "docs/audit/x6_relabel_check"
KEY_CSV = FORM_DIR / "answer_key_DO_NOT_OPEN.csv"
CONSENSUS_XLSX = FORM_DIR / "consensus.xlsx"
RESULT_JSON = PROJECT_ROOT / "experiments/results/relabel_human_check.json"
LLM_RESULT_JSON = RESULT_JSON.with_name("relabel_llm_check.json")
SAMPLE_SIZES = {"A": 200, "B1": 100, "B2": 100}
SEED = 42
VERDICTS = ("Y", "N", "U")
# 정규식이 놓친 명령 삽입은 이런 흔적이 있는 경로에 몰려 있을 것이므로 따로 뽑아 재현율 추정의 분산을 줄인다.
LOOSE_SHELL = re.compile(r"[;|&`$\n]|/etc/|/bin/|\bcmd(?:\.exe)?\b|\bpowershell\b", re.I)
HEADER = ("번호", "디코딩한 URL 경로 (판정 대상)", "원문 요청 (참고)", "판정 (Y/N/U)", "메모")


def form_path(rater: str) -> Path:
    return FORM_DIR / f"form_rater_{rater}.xlsx"


def url_path(text_raw: str) -> str:
    """text_raw 는 'URI\\nbody' 이다. 규칙(path_cmdi_mask)과 같은 방식으로 경로만 떼어 낸다."""
    return _decode(text_raw.split("\n", 1)[0].partition("?")[0])


def assign_strata(frame: pd.DataFrame) -> pd.Series:
    corrected = path_cmdi_mask(frame["text_raw"].tolist(), frame["label"].tolist())
    loose = frame["text_raw"].map(lambda text: bool(LOOSE_SHELL.search(url_path(text))))
    return pd.Series(["A" if hit else "B1" if near else "B2" for hit, near in zip(corrected, loose)], index=frame.index)


def visible(text: str) -> str:
    """엑셀이 거부하는 제어 문자를 판정자가 볼 수 있는 표기로 바꾼다(지우면 페이로드가 달라 보인다)."""
    return re.sub(r"[\x00-\x1f\x7f]", lambda m: f"\\x{ord(m.group()):02x}", text)


def write_form(path: Path, items: pd.DataFrame) -> None:
    book = Workbook()
    sheet = book.active
    sheet.append(HEADER)
    for row, item in enumerate(items.itertuples(), start=2):
        sheet.cell(row, 1, item.item_id)
        for column, text in ((2, url_path(item.text_raw)), (3, item.text_raw)):
            cell = sheet.cell(row, column, visible(text))
            # '=' 로 시작하는 페이로드가 수식으로 실행되지 않게 문자열로 고정한다.
            cell.data_type, cell.quotePrefix = "s", True
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    for column, width in zip("ABCDE", (8, 80, 60, 14, 30)):
        sheet.column_dimensions[column].width = width
    choices = DataValidation(type="list", formula1='"Y,N,U"', allow_blank=True)
    sheet.add_data_validation(choices)
    choices.add(f"D2:D{len(items) + 1}")
    sheet.freeze_panes = "A2"
    book.save(path)


def read_form(path: Path, expected_ids: set[int]) -> pd.Series:
    """빈칸이나 오타가 조용히 빠지면 κ 가 부풀 수 있으므로 하나라도 있으면 멈춘다."""
    rows = list(load_workbook(path, read_only=True).active.iter_rows(min_row=2, max_col=4, values_only=True))
    return check_votes(path, [(r[0], r[3]) for r in rows if r[0] is not None], expected_ids)


def read_llm_votes(rater: str, expected_ids: set[int]) -> pd.Series:
    path = FORM_DIR / f"llm_votes_{rater}.csv"
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    if table["item_id"].duplicated().any():
        raise ValueError(f"{path.name}: 같은 번호가 두 번 있습니다.")
    return check_votes(path, list(zip(table["item_id"], table["verdict"])), expected_ids)


def check_votes(path: Path, pairs: list[tuple], expected_ids: set[int]) -> pd.Series:
    votes = pd.Series({int(i): str(v or "").strip().upper() for i, v in pairs}, dtype=object)
    if set(votes.index) != expected_ids:
        raise ValueError(f"{path.name}: 항목 번호가 정답 키와 다릅니다.")
    invalid = votes[~votes.isin(VERDICTS)]
    if len(invalid):
        raise ValueError(f"{path.name}: 판정이 비었거나 Y/N/U 가 아닌 항목 {len(invalid)}건(번호 {list(invalid.index[:10])})")
    return votes.sort_index()


def agreement(key: pd.DataFrame, a: pd.Series, b: pd.Series) -> dict:
    groups = {"all": key.index, "A": key.index[key["stratum"].eq("A")], "B": key.index[key["stratum"].ne("A")]}
    # 두 사람이 한 가지 답만 냈으면 κ 가 0/0 이다. NaN 은 표준 JSON 이 아니므로 None 으로 남긴다.
    return {name: {"n": len(ids), "agree": float((a[ids] == b[ids]).mean()),
                   "kappa": None if len({*a[ids], *b[ids]}) == 1 else float(cohen_kappa_score(a[ids], b[ids], labels=list(VERDICTS)))}
            for name, ids in groups.items()}


def accuracy(key: pd.DataFrame, final: pd.Series, unsure_against_rule: bool = False) -> dict:
    """층별 Y 비율을 모집단 크기로 환산한다. U 는 N 으로 세되, 불리한 판에서는 B 층의 U 를 Y 로 센다."""
    rate, size = {}, {}
    for stratum, group in key.groupby("stratum"):
        yes = final[group.index].isin(("Y", "U") if unsure_against_rule and stratum != "A" else ("Y",))
        rate[stratum], size[stratum] = wilson_ci(int(yes.sum()), len(group)), int(group["population"].iloc[0])

    def recall(missed: tuple[str, ...], a_side: str, b_side: str) -> float | None:
        found = size["A"] * rate["A"][a_side]
        total = found + sum(size[s] * rate[s][b_side] for s in missed)
        return found / total if total else None

    return {"precision": rate["A"], "strata": rate, **{
        name: {"point": recall(missed, "point", "point"), "lo": recall(missed, "lo", "hi"), "hi": recall(missed, "hi", "lo")}
        for name, missed in (("recall_candidates", ("B1",)), ("recall_all", ("B1", "B2")))}}


def sample() -> None:
    from src.eval.relabel_eval import SPLITS, load_frames  # 채점에는 트랙 CSV 가 필요 없다

    existing = [p for p in (form_path("A"), form_path("B"), KEY_CSV) if p.exists()]
    if existing:
        raise FileExistsError(f"이미 있는 양식을 덮어쓰면 판정이 사라집니다: {[p.name for p in existing]}")
    frame = load_frames(SPLITS)
    frame = frame[frame["label"].isin(RELABEL_FROM)].reset_index(drop=True)
    frame["stratum"] = assign_strata(frame)
    frame["population"] = frame.groupby("stratum")["stratum"].transform("size")
    picked = pd.concat([frame[frame["stratum"].eq(s)].sample(n, random_state=SEED) for s, n in SAMPLE_SIZES.items()])
    # 번호가 층을 드러내지 않게 섞은 뒤 매기고, 두 사람의 제시 순서도 다르게 한다.
    picked = picked.sample(frac=1, random_state=SEED).reset_index(drop=True)
    picked["item_id"] = picked.index + 1
    FORM_DIR.mkdir(parents=True, exist_ok=True)
    picked[["item_id", "split", "row_id", "label", "stratum", "population"]].to_csv(KEY_CSV, index=False, encoding="utf-8")
    write_form(form_path("A"), picked)
    write_form(form_path("B"), picked.sample(frac=1, random_state=SEED + 1))
    print(picked.groupby(["stratum", "population"]).size())


def score(with_consensus: bool, llm: bool = False) -> None:
    key = pd.read_csv(KEY_CSV).set_index("item_id").sort_index()
    ids = set(key.index)
    a, b = ((read_llm_votes(r, ids) if llm else read_form(form_path(r), ids)) for r in "AB")
    result = {"agreement": agreement(key, a, b)}
    open_ids = [i for i in key.index if a[i] != b[i] or a[i] == "U"]
    if with_consensus:
        final = a.copy()
        if open_ids:
            final.update(read_llm_votes("C", set(open_ids)) if llm else read_form(CONSENSUS_XLSX, set(open_ids)))
        disputed = a.copy()
        disputed[open_ids] = "U"
        result |= {"main": accuracy(key, final), "unsure_against_rule": accuracy(key, final, True),
                   "disputed_against_rule": accuracy(key, disputed, True)}
        main_ = result["main"]
        # 사람 검증과 같은 말로 인용되지 않게 LLM 판정은 키 이름부터 다르게 남긴다.
        result["llm_criteria_met" if llm else "validated"] = bool(main_["precision"]["lo"] >= 0.95 and (main_["recall_candidates"]["point"] or 0) >= 0.90
                                   and (result["agreement"]["all"]["kappa"] or 0) >= 0.80)
    elif llm:
        print("판정자 C 가 볼 번호:", open_ids)
    elif open_ids and not CONSENSUS_XLSX.exists():
        # 합의 양식에는 층·원 라벨을 싣지 않는다. 합의도 눈가림 상태에서 한다.
        source = {r[0]: r for r in load_workbook(form_path("A"), read_only=True).active.iter_rows(min_row=2, values_only=True)}
        book = Workbook()
        book.active.append((*HEADER[:3], "합의 판정 (Y/N/U)", "A 판정", "B 판정"))
        for row, i in enumerate(open_ids, start=2):
            for column, value in enumerate((i, source[i][1], source[i][2], None, a[i], b[i]), start=1):
                cell = book.active.cell(row, column, value)
                if column in (2, 3):
                    cell.data_type, cell.quotePrefix = "s", True
        book.save(CONSENSUS_XLSX)
        print(f"합의가 필요한 {len(open_ids)}건: {CONSENSUS_XLSX.relative_to(PROJECT_ROOT)}")
    out = LLM_RESULT_JSON if llm else RESULT_JSON
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sample", action="store_true")
    mode.add_argument("--score", action="store_true")
    parser.add_argument("--consensus", action="store_true", help="합의 판정까지 반영해 정밀도·재현율을 낸다")
    parser.add_argument("--llm", action="store_true", help="사람 양식 대신 LLM 판정 CSV 를 채점한다")
    args = parser.parse_args()
    sample() if args.sample else score(args.consensus, args.llm)
