"""X0 칸 표시 규칙: 위치별 분리, 단독 적중, 쏠림과 전면 미부여의 구분."""
import pandas as pd

from src.analysis import srbh_position_audit as A


def _raw(uri, body="", ua=""):
    return {"request_http_request": uri, "request_body": body, "request_cookie": "",
            "request_user_agent": ua, "request_referer": ""}


def test_position_split_and_flags():
    rows, combo = [], []
    for i in range(60):
        rows.append(_raw(f"/a{i}%3Fq%3Bcat%20/etc/passwd")); combo.append("66")        # %3F 는 경로에 남는다
        rows.append(_raw(f"/a?x={i};cat+/etc/passwd")); combo.append("88+126")
        rows.append(_raw("/a", ua=f"<script>{i}")); combo.append("000")                 # 대조 위치 없음
    rows.append(_raw("/;cat /etc/passwd", body="<script>")); combo.append("66")         # 두 칸 적중 → 판정 제외
    places = A.split_locations(pd.DataFrame(rows))
    hits = A.pattern_hits(places)
    table = A.flag_cells(A.cell_table(places, hits, pd.Series(combo), True)).set_index(["pattern", "location"])
    assert table.loc[("shell", "path"), "flag"] == "skewed" and table.loc[("shell", "path"), "units"] == 60
    assert table.loc[("shell", "query"), "flag"] == "contrast"
    assert table.loc[("script", "user_agent"), "flag"] == "never_labeled"
    assert table.loc[("sql", "path"), "flag"] == "too_few"
    assert A.verdict(table.reset_index()) == "사례 보고"
