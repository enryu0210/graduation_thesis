"""중단된 CV 를 fold 단위로 이어도 한 번에 돈 결과와 같은지 확인한다."""
import json
import sys

import numpy as np
import pytest

from src.eval import cross_validate as cv


@pytest.fixture
def run(tmp_path, monkeypatch):
    """학습만 가짜로 바꾼 main() — 실제 fold 분할·저장·이어하기 경로를 그대로 지난다."""
    monkeypatch.setattr(cv, "RESULTS_DIR", tmp_path / "results")
    monkeypatch.setattr(cv, "CHECKPOINT_DIR", tmp_path / "ckpt")
    y = np.array([0, 1] * 50)
    monkeypatch.setattr(cv, "load_text_pool", lambda *a, **kw: (["a"] * 100, y, ["Normal", "SQLi"]))
    monkeypatch.setattr(cv.M, "format_summary", lambda *a: "")
    monkeypatch.setattr(cv.M, "TARGET_FPRS", [])

    def _run(stop_at=None, epochs=3):
        trained = []

        def fake_fold(model, x, labels, classes, tr, va, te, args, *, fold_probabilities, **kw):
            trained.append(int(te[0]))
            if len(trained) == stop_at:
                raise KeyboardInterrupt      # PC 종료 흉내
            noise = np.random.rand()          # fold 시드에만 의존해야 한다
            for_split = lambda idx: np.full((len(idx), 2), 0.5)
            fold_probabilities.append({"val_idx": va, "val_probs": for_split(va),
                                       "test_idx": te, "test_probs": for_split(te)})
            return {"macro_f1": noise}

        monkeypatch.setattr(cv, "run_fold_torch", fake_fold)
        monkeypatch.setattr(sys, "argv", ["cv", "--model", "charcnn", "--save-probs", "--max-len", "4",
                                          "--epochs", str(epochs)])
        if stop_at:
            with pytest.raises(KeyboardInterrupt):
                cv.main()
            return len(trained), None
        cv.main()
        out, = cv.RESULTS_DIR.glob("cv_*.json")
        result = json.loads(out.read_text(encoding="utf-8"))["summary"]["macro_f1"]["per_fold"]
        out.unlink()
        return len(trained), result

    return _run


def test_resume_matches_uninterrupted_run(run):
    _, whole = run()
    run(stop_at=3)                       # fold 1·2 완료, 3 도중 중단
    assert not list(cv.RESULTS_DIR.glob("cv_*.json"))
    trained, resumed = run()
    assert trained == 3 and resumed == whole
    assert run()[0] == 5                 # 끝난 뒤에는 조각이 남지 않아 새로 학습한다


def test_changed_setting_is_not_mixed(run):
    run(stop_at=3)
    assert run(epochs=4)[0] == 5
