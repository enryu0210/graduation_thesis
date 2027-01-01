"""X3 이동 규칙과 뒤집힘 집계."""
import numpy as np

from src.eval.position_counterfactual import build_pairs, check_pairs, flip_rates, query_to_path


def test_query_to_path_moves_only_the_payload_argument():
    uri = "/blog/a.php?ver=4.9%26cat+%2Fetc%2Fpasswd&x=1"
    assert query_to_path(uri, 0, "encoded") == "/blog/a.php/4.9%26cat+%2Fetc%2Fpasswd?x=1"
    assert query_to_path(uri, 0, "slash") == "/blog/a.php/4.9%26cat+/etc/passwd?x=1"
    assert query_to_path("/blog/?ver=1%26sleep+5", 0, "encoded") == "/blog/1%26sleep+5"


def test_pairs_put_the_command_only_at_the_destination():
    texts = ["/blog/?v=1%26sleep+15%26\n", "/blog/a%26sleep+15%26/\n", "/blog/?p=3\n", "/blog/\nx=1%26sleep+5"]
    labels = np.array(["CommandInjection", "SQLInjection", "Normal", "CommandInjection"])
    pairs = build_pairs(texts, labels)
    report = check_pairs(texts, pairs)
    assert pairs["q2p_slash"][0].tolist() == [0]           # 바디 명령은 대상이 아니다
    assert (report["q2p_slash"]["cmd_in_path"], report["q2p_slash"]["cmd_in_query"]) == (1, 0)
    assert (report["p2q"]["cmd_in_path"], report["p2q"]["cmd_in_query"]) == (0, 1)


def test_flip_rate_counts_only_pairs_that_started_on_target():
    before, after = np.array([1, 1, 0, 1]), np.array([1, 2, 1, 2])
    row = flip_rates(before, after, np.array([1, 2, 2, 3]), target=1, n_classes=3)
    assert (row["n_base"], row["n_flip"], row["to"]) == (3, 2, [0, 1, 2])


def test_verdict_passes_only_when_original_labels_flip_much_more():
    from src.eval.position_counterfactual import FORMS, verdict

    def rates(lost):   # fold 마다 조금씩 다르게 둬야 분산이 0 이 아니다
        after = np.ones(500, int)
        fold = np.repeat(np.arange(1, 6), 100)
        for k in range(1, 6):
            after[np.where(fold == k)[0][:max(lost + k - 3, 0)]] = 2
        return flip_rates(np.ones(500, int), after, fold, 1, 4)
    table = {(m, lab, f): rates({"original": 80, "corrected": 0}[lab]) for m in ("charcnn", "distilbert")
             for lab in ("original", "corrected") for f in FORMS}
    out = verdict(table)
    assert all(r["pass"] for r in out["J1_label_causes_flip"].values())
    assert not any(r["pass"] for r in out["J2_bert_flips_more"].values())   # 두 모델이 같으면 통과하지 않는다
    assert all(r["pass"] for r in out["J3_corrected_stable"].values())


def test_fold_predict_returns_rows_in_input_order(tmp_path, monkeypatch):
    """길이순으로 묶어 채점하므로, 원래 순서로 되돌리지 않으면 짝이 어긋난 채 조용히 집계된다."""
    import torch
    import train
    from src.eval import position_counterfactual as P

    class FirstByte(torch.nn.Module):
        def forward(self, x):
            return torch.nn.functional.one_hot(x[:, 0] % 4, 4).float()

    (tmp_path / "t_ckpt").mkdir()
    torch.save({"model": "charcnn", "state_dict": {}, "test_idx": [0]}, tmp_path / "t_ckpt" / "fold1.pt")
    monkeypatch.setattr(P, "CKPT_DIR", tmp_path)
    monkeypatch.setattr(train, "build_model", lambda *_: FirstByte())
    texts = [chr(97 + i % 7) + "x" * (i * 37 % 200) for i in range(150)]
    expected = P.CV.encode_byte_matrix_int16(texts, 48 * 48)[:, 0] % 4
    pred = P.fold_predict("t", "charcnn", 1, texts, torch.device("cpu"))[0]
    assert len(set(expected.tolist())) == 4 and np.array_equal(pred, expected)


def test_seed_repeat_is_judged_on_new_seeds_only():
    """이미 본 seed 42 가 통과했다는 이유로 '반복됨'이 되면 안 된다."""
    from src.eval.position_counterfactual import seed_tags, summarize

    def result(ok, rate):
        return {"verdict": {"J1": {"a": {"pass": ok}}}, "q2p": {"a": {"rate": rate}}}
    out = summarize({42: result(True, 0.6), 43: result(True, 0.5), 44: result(False, 0.1)})
    assert out["repeat"]["J1"]["a"]["verdict"] == "seed_dependent"
    assert abs(out["flip_rate"]["a"]["mean"] - 0.4) < 1e-9
    assert seed_tags(43)["charcnn", "corrected"] == "srbh_4class_charcnn_raw_rlpo_sealed_s43_ckpt"
