"""
Phase 11 — 산출물 tag 규칙 (단일 진실 소스)

왜 별도 모듈인가:
    tag 는 "어떤 실험인지"를 파일명으로 구분하는 유일한 장치다. 규칙이 여러 파일에
    복사돼 있으면 한 곳만 갱신됐을 때 **서로 다른 실험이 같은 파일을 덮어쓴다.**
    이 프로젝트는 그 사고를 이미 두 번 겪었다:
      - 커밋 5eede2f: RGB 채널 조합이 전부 '_rgb' 로 저장돼 상호 덮어쓰기
      - docs/09 §9.7: run_evasion 의 tag 에 운영점 τ 축이 없어 덮어쓸 구조였음
    Phase 11 에서 방어 축(defense/분할/증강비율)이 추가되면 규칙 사본이 4곳
    (train / cross_validate / cascade / run_evasion)이 되므로, 규칙 자체를 여기로 모은다.

tag 형식:
    {track}_{model}_{text}{채널}{폭}{패치}{lr}{토큰}{필드}{봉인}{CV seed}{묶음 분할}{보조가중치}{방어}{_bal}
    예) payload_4class_csicnorm_cnn_raw_rgb_def-advtrain_SA_r0.5_bal
        payload_4class_cnn_raw                      (기본값만 쓰면 접미사 없음)

"기본값이면 접미사를 생략한다"는 관습을 지킨다 — 그래야 Phase 4~10 의 기존 산출물
파일명과 100% 호환되고, 과거 결과를 재생성 없이 계속 쓸 수 있다.
"""

from __future__ import annotations

import data_image

# 기본 학습률. "기본값이면 _lr 접미사 생략" 판정의 기준값이며, CNN 기준으로 검증된 값이다
# (단일 ViT 는 이 값에서 발산한다 — docs/08 §9.1).
DEFAULT_LR = 1e-3

# 적대적 증강 기본값. tag 와 CLI 기본값이 어긋나면 파일명이 실험을 잘못 표현하므로
# train.py 와 여기서 같은 상수를 본다.
DEFAULT_AUG_RATIO = 0.5
DEFAULT_AUG_BUDGET = 3

DEFENSE_MODES = ("none", "advtrain", "norm")

# Phase 12 (M4) 조기종료 축. 보조 헤드 손실 가중치는 **학습을 가르는 축**이라 체크포인트 tag 에
# 들어가고, 조기종료 임계값은 **추론 손잡이**라 결과 tag 에만 들어간다(τ 와 같은 성격).
# 기본값이면 접미사를 생략해 기존 파일명과 호환된다.
DEFAULT_AUX_WEIGHT = 0.3

# 조기 종료 인내 기본값(cross_validate.py --patience 기본). 이 값이면 접미사를 생략한다.
DEFAULT_PATIENCE = 5


def defense_suffix(defense: str = "none", mutation_split: str | None = None,
                   aug_ratio: float | None = None) -> str:
    """방어 축 접미사.

    - none     : ""                          (기존 산출물과 파일명 호환)
    - norm     : "_def-norm"                 (입력 정규화는 학습 데이터를 안 바꿈 → 축이 없음)
    - advtrain : "_def-advtrain_{분할}_r{비율}"  (분할·비율이 다르면 완전히 다른 실험)
    """
    if defense in (None, "none"):
        return ""
    if defense == "norm":
        return "_def-norm"
    if defense == "advtrain":
        if mutation_split is None or aug_ratio is None:
            raise ValueError("advtrain 은 mutation_split 과 aug_ratio 가 필요합니다(tag 를 가르는 축)")
        return f"_def-advtrain_{mutation_split}_r{aug_ratio:g}"
    raise ValueError(f"알 수 없는 방어 방식: {defense} (가능: {DEFENSE_MODES})")


def aux_weight_suffix(aux_weight: float | None = None) -> str:
    """조기종료 보조 헤드 손실 가중치 접미사(학습 축).

    ⚠️ 조기종료 모델은 이름(`cnn_ee`)이 이미 tag 에 들어가므로 축이 하나 더 필요한 이유는
    "같은 조기종료 모델을 서로 다른 가중치로 학습한 것"을 구분하기 위해서다. 이 축이 없으면
    가중치 ablation 이 서로 덮어쓴다(커밋 5eede2f 형 사고).
    """
    if aux_weight is None or aux_weight == DEFAULT_AUX_WEIGHT:
        return ""
    return f"_aw{aux_weight:g}"


def exit_suffix(exit_threshold: float | None = None) -> str:
    """조기종료 임계값 접미사(추론 축 — 결과 파일에만 붙인다).

    체크포인트에는 붙이지 않는다. 임계값이 달라도 가중치는 같은 파일이며, 이 값은
    캐스케이드의 τ 처럼 val 에서 골라 test 에 1회 적용하는 운영점이기 때문이다.
    None(= 조기종료를 쓰지 않음/기본 운영점)이면 생략해 기존 파일명과 호환된다.
    """
    if exit_threshold is None:
        return ""
    return f"_ex{exit_threshold:g}"


def build_tag(track: str, model: str, text: str = "raw", *,
              channels: str = "gray", encoders: tuple[str, str, str] | None = None,
              patch: str | None = None, lr: float | None = None,
              balance: bool = False, defense: str = "none",
              mutation_split: str | None = None, aug_ratio: float | None = None,
              aux_weight: float | None = None,
              fields: str | None = None, sealed_test: bool = False,
              width: float | None = None, cv_seed: int | None = None,
              group_template: bool = False, max_tokens: int | None = None,
              patience: int | None = None, relabel: bool = False,
              original_folds: bool = False) -> str:
    """산출물/체크포인트 공통 tag 를 만든다.

    인자는 "이미 결정된 값"만 받는다(모델이 이미지인지 등의 판정은 호출부 책임).
    - channels/encoders : data_image._channel_suffix 를 그대로 재사용(저장·로드 파일명 일치)
    - patch             : ViT 전용. None 이면 생략
    - lr                : DEFAULT_LR 이거나 None 이면 생략
    - defense 계열      : defense_suffix 참조
    - aux_weight        : 조기종료(cnn_ee) 전용. 기본값이거나 None 이면 생략
    - width             : 얕은 CNN 채널 배율(T4b). 1.0 이거나 None 이면 생략
    - cv_seed           : 교차검증 fold seed. 42(기존 산출물의 seed)이거나 None 이면 생략 —
                          축이 없으면 확인 실험(seed 43~)이 seed 42 산출물을 덮어쓴다
    - group_template    : 템플릿 묶음 분할(T5). fold 배정 자체가 달라 일반 CV 산출물과 갈라야 한다
    - max_tokens        : 토큰 모델(distilbert) 입력 길이(E12). 512(E10·E11 산출물의 값)이거나 None 이면 생략 —
                          축이 없으면 128 토큰판이 512 판본을 덮어쓴다
    - patience          : 조기 종료 인내(E16). 5(기존 산출물의 값)이거나 None 이면 생략 —
                          축이 없으면 인내 10 대조가 기본 실행을 덮어쓴다
    - relabel           : SR-BH 경로 명령 삽입(SQLi·Normal 라벨)을 CmdI 로 보정한 라벨(E17, srbh_track.path_cmdi_mask).
                          라벨 자체가 달라 fold 배정도 달라진다 → 원 라벨 산출물과 반드시 갈라야 한다
    - original_folds    : 보정 라벨로 학습하되 fold 는 원 라벨로 배정(X3·X4). _rlp 와 학습 행이 달라 갈라야 한다
    """
    ch_tag = data_image._channel_suffix(channels, encoders)
    width_tag = "" if width in (None, 1.0) else f"_w{width:g}"
    patch_tag = f"_p{patch}" if patch else ""
    lr_tag = "" if (lr is None or lr == DEFAULT_LR) else f"_lr{lr:g}"
    lr_tag += "" if max_tokens in (None, 512) else f"_tok{max_tokens}"
    lr_tag += "" if patience in (None, DEFAULT_PATIENCE) else f"_pat{patience}"
    # F2는 기본 입력과 같으므로 별도 실험 이름을 만들지 않는다.
    fields_tag = "" if fields in (None, "F2") else f"_f{fields}"
    fields_tag += ("_rlpo" if original_folds else "_rlp") if relabel else ""
    sealed_tag = "_sealed" if sealed_test else ""
    seed_tag = "" if cv_seed in (None, 42) else f"_s{cv_seed}"
    seed_tag += "_gtpl" if group_template else ""
    aw_tag = aux_weight_suffix(aux_weight)
    def_tag = defense_suffix(defense, mutation_split, aug_ratio)
    bal_tag = "_bal" if balance else ""
    return f"{track}_{model}_{text}{ch_tag}{width_tag}{patch_tag}{lr_tag}{fields_tag}{sealed_tag}{seed_tag}{aw_tag}{def_tag}{bal_tag}"
