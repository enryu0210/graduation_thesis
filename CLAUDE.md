# 프로젝트: 웹 공격 탐지 데이터셋(SR-BH 2020)의 라벨 특이점과 라벨 품질 (졸업논문)

## 워크플로우
- 결정·실측·리스크는 `docs/14` §8 에 이어 적는다. 지운 문서(2026-11-04 옛 Phase 문서 `docs/01`~`11`·옛 그림, 2026-12-15 캐스케이드 시기 보고서·대체된 기여 문서)는 `docs/DELETED_DOCS.md` 로 되살려 읽는다. `preprocess.py`·`eda.py`·`train.py` 가 지운 파일을 다시 만들면 커밋하지 말 것.
- 📌 **지금 진행 문서**: `docs/paper_write/EXPERIMENT_OPTIONS_2026-12-15.md`(추가 실험 후보 X0~X7) · `docs/paper_write/label_error_literature_2026-12-15/REPORT.md`(라벨 오류 논문 작성 관행·절 구성안).
  ⚠️ 마스터 설계 문서·`CURRENT_BASELINE.md`·`SUBMISSION_ROADMAP.md`·`RESULTS_FOR_WRITING.md`·`draft_kiisc_submission.md`·논문 제목은 **아직 12-15 이전(캐스케이드 축)** 이다 → 새 축으로 다시 쓰기 전에는 수치 출처로만 읽는다.
- 문서 찾기: `graphify query "E10"` · `graphify explain "DL-A"`(하이픈 이름은 query 로 안 잡힘) · `graphify path "RQ5" "E15" --undirected`(갱신: `python docs/build_docs_graph.py` 뒤 `graphify cluster-only . --no-label`). ⚠️ `graphify extract`·`graphify label` 은 미발표 본문을 외부 LLM 으로 보내므로 쓰지 말 것.
- 실측 지표 → `experiments/results/*.json`(⚠️ 전체 .gitignore, 재생성으로 확보 — 커밋 대상 아님), 그림 → `docs/figures/`(추적·커밋 대상).
- 커밋/푸시 대상 브랜치는 **`main`**. (`phase1-data-acquisition` 은 삭제된 옛 브랜치 이름.)
- git 커밋 메시지(한글 여러 줄)는 파일로 써서 `git commit -F <file>` 사용. Bash 도구에서 PowerShell here-string(`@'...'@`)은 메시지가 깨짐.
- ⚠️ 노트북·데스크톱 양쪽에서 작업 → **착수 전 `git fetch` 필수**(실제 사고: `docs/08` 과 모델명 `hybrid` 충돌 → push 거부 후 리베이스·개명 재작업).
- 커밋 전 `python -m pytest tests/ -q` 실행(~40초, GPU 불필요). 노트북은 `transformers` 미설치라 `test_distilbert_trims_padding_without_changing_logits` 1건 실패가 정상이다.
- 모든 작업(코드 포함)은 Claude 가 직접 한다 — 외부 코딩 도구 위임 없음(2026-10-27).
- ⚠️ `liteLLM` 라이브러리 사용 금지(보안 문제).
- ⚠️ 프로젝트 루트의 `.e1-e5-test-tmp-20260915*`·`.evasion-verification-tmp`·`.metrics-test-tmp-20260915` 는 권한이 잠긴 옛 테스트 임시 폴더다(git 경고의 원인). 관리자 PowerShell 에서만 지워진다.

## 논문 축 (2026-12-15 재설정 · docs/14 §8.47)
- 📌 **주 기여 = SR-BH 라벨 특이점의 발견과 라벨 품질.** 캐스케이드(속도–정확도 교환)는 주 기여에서 뺐다. 지도교수 의견: 이것만으로는 부족 → 추가 실험(X0~X7)으로 보강해 제출.
- **핵심 사실(docs/14 §8.45)**: URL **경로**의 셸 명령 삽입은 CmdI 라벨 0행 — SQLi 17,644행(그중 SQL 흔적 없는 **보정 대상 17,643**) · Normal 8,711. 원 라벨 char-CNN 의 SQLi→CmdI 오답 192건 중 95건이 이 행.
  도구: `relabel_eval.py --audit|--analyze`, `cross_validate.py --relabel-path-cmdi`(tag `_rlp`, 텍스트 모델·F2 전용). 보정 행 목록 `docs/audit/srbh_path_cmdi_relabel.csv`.
- **E17 판정(11-22)**: 보정 라벨에서 DistilBERT·캐스케이드의 CmdI 이득 **"유지 확인 안 됨"**(+0.04~0.06%p, p 0.30~0.66). char-CNN 단독 Macro-F1 0.996, 캐스케이드 넘김 0.01%(기존 τ 규칙 운영점).
  ⚠️ "캐스케이드가 필요 없다"는 **기존 τ 운영점 한정** — 넘김 예산을 고정한 상한은 X7 에서 쟀다(아래).
  ⚠️ `_rlp` 는 fold 배정이 원 라벨과 달라 **짝 비교 불가**(X4 가 해결 후보).
- **원인 근거**: CRS 3.3.0 의 명령 주입 규칙(932xxx)은 URL 경로를 검사하지 않는다(규칙 파일 + X1 재생으로 확인). "왜 SQLi 로 갔나"는 CRS 규칙으로 재현되지 않아 여전히 미확정.
- ⚠️ **신규성(12-27 겹침 실측, docs/14 §8.51.1)**: Normal 쪽 보정 8,711행은 X-WAD 가 이미 전부 고쳤다 → 새 발견으로 쓰지 말 것. SQLi 쪽 17,643행은 X-WAD·SC-SecMHAD 의 범위 밖이지만, "공격 라벨도 틀렸다"는 지적은 Cujbă 외(Appl. Sci. 2026)가 먼저 했다. → "최초" 금지, "검색 범위에서 보고를 찾지 못함"은 **위치 규칙성**에만. 차별화 축 = 위치(경로)·SQLi 쪽 범위·CRS 규칙 원인·모델 비교 결론 영향. 도구 `src/analysis/srbh_prior_work_overlap.py`.
- ❌ 쓰지 말 것: "공격 종류 오탐 개선" · "CmdI 정밀도 93.9→97.3% 개선" · "DistilBERT 가 공격 종류를 더 잘 구분한다"(원 라벨에서만 성립, 단서 없이 금지).
- ⚠️ 보정 규칙은 정규식·1인 설계 → X6 은 LLM 판정으로 대체했고, 심사에서 사람 검증을 물을 수 있다. 10-31 의 T8(2인 감사) 생략 결정은 꼬리 라벨 감사 대상이었다.
  꼬리 라벨 감사(`docs/audit/srbh_tail_label_audit.csv`, LLM 1인): 1차 확신 오답의 70.9% 가 라벨 불일치 → 한계 절에 "가능성" 수준으로만.
- **X2 판정(12-21, docs/14 §8.48)**: Confident Learning 은 경로 명령 행을 **0.18%** 만 표시(무작위 뒤집기 대조 71.7%) → "CL 은 이 특이점을 놓친다". 도구 `label_issue_cl.py --control|--analyze`. ⚠️ 대조가 방향 무작위라 "체계성 때문"은 단서 병기.
- **X0 판정(12-27, docs/14 §8.49)**: 쏠림 칸 = 셸 명령×경로(0%)·스크립트 태그×경로(6.3%), SQL×경로는 정상(95.1%) → "체계적 라벨 편향". 도구 `src/analysis/srbh_position_audit.py`. ⚠️ Normal 탐침 설명 비율은 경계값 → "약 80%"로만.
- **X6 판정(12-27, docs/14 §8.50)**: 사람 대신 LLM 2종이 판정(사용자 결정) — 정밀도 200/200(하한 98.1%)·재현율 99.5%·판정자 간 κ 1.00 → "LLM 판정 기준을 충족". ⚠️ "평가자 2인"·"사람 검증"·"검증됨" 금지, 같은 계열 모델·불완전한 눈가림을 한계로 병기. 채점 `relabel_human_check.py --score --llm --consensus`.
- **X1 판정(12-27, docs/14 §8.51)**: 경로 셸 명령 0/3,000 적중, 쿼리로 옮기면 90.3% → "규칙의 검사 범위가 라벨에 남았다". SQLi 라벨은 PL1~4 어디서도 재현 안 됨. 도구 `srbh_crs_replay.py`(Docker 필요). ❌ "SQLi 규칙이 잘못 잡았다"·"PL3 으로 수집됐다" 금지. 스크립트 태그 원인은 "설명과 맞는다"까지만.
- **X7 결과(12-27, docs/14 §8.52, 사후 탐색)**: 보정 라벨에서 char-CNN 오답의 76~78% 를 DistilBERT 도 틀리고, 넘김 예산 0.5~5% 로도 오답은 최대 7% 만 준다. 도구 `relabel_eval.py --ceiling`. ❌ "캐스케이드는 필요 없다" 단정 금지(모델 쌍·데이터셋 1개).
- **X5-a 판정(12-27, docs/14 §8.53)**: 다른 서버의 CRS 기록에서도 932 적중 4,798건 중 경로 0건 → 검사 범위의 확인일 뿐이다. ❌ "다른 데이터셋에서도 라벨 누락" 금지(걸린 요청만 있는 자료). 도구 `crs_log_position_audit.py`.
- **X3 판정(12-27, 시드 3회 확인 01-01, docs/14 §8.54·§8.57)**: 쿼리의 명령을 경로로 옮기면 원 라벨 모델의 답이 뒤집힌다(세 시드 평균 char-CNN 43~67%, DistilBERT 96~99%) → "원 라벨 모델은 위치를 배웠다". 보정 뒤에는 `%2F` 판만 안정하고 `/` 판은 16~31% 남는다(세 시드 공통). 도구 `position_counterfactual.py --analyze [--seed N]`·`--summary`. ❌ "보정하면 위치 의존이 사라진다"·"회피를 막는다" 금지.
- **X5-b 판정(12-27, docs/14 §8.55)**: 외부 페이로드에서는 보정 효과 "확인 안 됨"(경로 +1~9%p), DistilBERT 는 쿼리 탐지가 20.6→11.8% 로 떨어졌다. 도구 `external_payload_transfer.py`. ❌ "보정하면 더 좋은 탐지기가 된다"·"보정에 부작용이 없다" 금지.
- **교수 의견(12-28)·오답 재집계(docs/14 §8.56)**: 두 번째 기여의 중심은 X3(시드 3회 반복 완료), 캐스케이드는 본문 반 쪽 사례. 원 라벨 char-CNN 의 SQLi→CmdI 오답 중 보정 대상은 실행에 따라 31.5~49.5%(192 중 95, 252 중 82) → ❌ "절반이 라벨 오류" 단정 금지. DistilBERT 의 같은 오답은 시드마다 2~171건이다.
- 사전 판정 규칙은 `docs/paper_revision/03_prereg_v2.md` 에 **실험 착수 전 커밋**(E17 방식). 결과를 본 뒤 규칙을 고치면 사후 탐색으로 기록.
- ⚠️ **RQ 번호는 재배열 금지**(코드 주석·옛 기록에 박혀 있음). 새 질문은 뒤 번호로 추가. RQ1·RQ4 는 논문 제외(결번 보존).
- ⚠️ `docs/thetics/` 는 .gitignore 대상(PDF 미추적) → 수집 목록의 유일한 추적본은 `docs/12` §1. 논문을 추가하면 docs/12 도 함께 갱신.

## 캐스케이드 시기(~2026-11-17) 결과 — 인용할 때만
수치·판정 원문은 `docs/14` §8.2~§8.43, 주장 강도는 마스터 §11. 여기에 다시 옮겨 적지 않는다. 인용하면 아래를 지킨다.
- 5.07배는 2기 트랙 값 — 3기 수치 없이 쓰지 말 것. 속도 배수는 2차 기준 모델을 명시해 병기.
- **"CPU·배치 1 속도 이득"은 철회**(E1 공정 지연: 캐스케이드는 char-CNN 단독의 0.27배). `cascade.measure_latency` 값(1.22·1.45·1.01·1.28배 등)은 "추론만·2,304 채움" 기준 → 헤드라인 금지. 지연은 `latency_fair.py` 로 잰다.
- DL-A(char-CNN → DistilBERT) "재구현 DistilBERT 보다 위"는 **seed 42 한정**(seed 43 재현 실패, E11). 배수 평균은 `dl_a.pooled_speedup`(조화평균). E12~E15 지연은 E12 실행(`dl_a_latency_srbh_4class_tok512-128.json`) 값만.
- 넘김 판단(G2 등) "개선" 금지 — 새 seed 에서 재현 안 됨(E13). 게이트 비교는 r_N·π 재가중 배수를 병기.
- DL-C(`charcnn_ee`) 이득은 넘김이 아니라 보조 헤드 자체 → "2차 모델 압축"으로만.
- F7 → "DeepSloth slowdown 공격의 problem-space 도메인 이전", M1 → "Feature Squeezing 대비 추가 비용 0". "새 공격면 발견"·"새 발상" 금지.
- TF-IDF 단독(0.29ms, F1 0.938)이 RGB 1차 캐스케이드보다 빠르다 → 캐스케이드 주장은 F1 > 0.94 구간 한정.
- RGB CNN 1차에서 잰 결과(G1·G3·G6·H-G4 등)를 딥러닝 구성의 근거로 옮겨 쓰지 말 것. `cnn_1d` 채택(E2) 이전 실험은 전부 `cnn` 1차 값.
- 실사용자 층 FPR 이 스캐너 층의 약 8배(char-CNN F2 2.73% vs 0.36%) → FPR 은 층 병기.

## 데이터 파이프라인
- `data/processed`, `data/images` 는 .gitignore(대용량). 재생성으로 확보:
  - `python src/data/preprocess.py`  (seed=42 결정론, CSV 3분할 생성)
  - `python src/imaging/build_image_dataset.py --track <트랙>`  (.npz 생성)
- 옛 트랙: `payload_4class` · `payload_4class_csicnorm` · `csic_binary` · 흐름 트랙 `ustc_flow_binary`(`download_ustc.py` → `build_flow_dataset.py`, 현재 논문 미사용).
- **주 트랙 `srbh_4class`**(SR-BH 2020, docs/13 §2.5.3) — 재생성 순서가 고정이다:
  `download_srbh.py` → `audit_srbh_labels.py`(E1-a 목록 `data/processed/srbh_audit_flags.csv`) → `process_track('srbh_4class')` → `build_image_dataset.py --track srbh_4class --channels rgb`.
  ⚠️ 감사 CSV 없이 트랙을 만들면 에러로 멈춘다(라벨 노이즈가 조용히 섞이는 것 방지). 클래스명은 `CodeInjection`(XSS 아님 — 실데이터는 PHP 코드 주입 탐침).
  ⚠️ 트랙 `text_raw` 는 **URI+body(F2)** 로 확정(2026-10-04, docs/14 §8.2 — F3(+cookie) 이득은 출처 판정불가).
  ⚠️ `run_evasion.py` 에는 이 트랙이 **의도적으로 없다**(`mutations.py` 가 `XSS` 라벨명에 묶임) → SR-BH 반사실 실험(X3)은 새 스크립트가 필요.
  ⚠️ `payload_3class` 원본이 없는 기기에서 `preprocess.py` 를 인자 없이 돌리면 docs/03 의 기존 트랙 기록이 "[건너뜀]"으로 지워진다 → `process_track` 직접 호출.
- RGB(사용자 선택): `build_image_dataset.py --channels rgb [--rgb-encoders raw_byte,char_class,local_entropy]`. 인코더는 `src/imaging/channel_encoders.py` 레지스트리, npz 는 `_rgb` 접미사.
  ⚠️ RGB npz 파일명 약어 `_ENCODER_ABBR` 는 build_image_dataset.py 와 data_image.py 두 곳에 중복 → 인코더 추가 시 동시 갱신.
- ⚠️ `preprocess.py <단일트랙>` 은 `docs/03_preprocessing_notes.md` 를 그 트랙만으로 덮어씀.
- ⚠️ 새 CSV 트랙 추가 시 `--track` choices 를 5곳에서 함께 갱신: preprocess.py(TRACKS/REQUIRED_FILES), build_image_dataset.py, baseline_tfidf.py, diagnose_payload_bias.py, train.py.
  + CV·캐스케이드에 쓸 트랙이면 `cross_validate.py`·`cascade.py` 도(`srbh_4class` 는 7곳 등록). 비-CSV 트랙은 train.py 한 곳만.
- ⚠️ 새 `data/raw/<dataset>/` 는 자동 무시 안 됨 → `.gitignore` 에 수동 추가. 재현은 다운로드 스크립트로 보장.
- ⚠️ `.gitignore` 는 **인라인 주석 불가**(줄 전체가 패턴). 규칙 추가 후 `git check-ignore -v <경로>` 로 반드시 확인.

## 모델 / 학습
- 이미지 모델(같은 npz 입력): `cnn` · `cnn_ee`(조기종료) · `vit` · `hybrid`(CNN stem+Transformer) · E2 변형 `cnn_crop8`·`cnn_gmp`·`cnn_1d` — `src/models/cnn.py`, `vit.py`.
  텍스트 모델: `charcnn` · `charcnn_tiny` · `charcnn_ee`(k3 분기 보조 헤드) · `charcnn_k3` · `bilstm`(`text_models.py`) · `distilbert`(HF `distilbert-base-uncased`, 토큰 512, CV 전용). sklearn 베이스라인 `baseline_tfidf.py`.
  ⚠️ 새 텍스트 모델은 `train.TEXT_MODELS`·`cross_validate.TEXT_NN_MODELS` 2곳, 다중 헤드면 `train.MULTI_HEAD_MODELS` 도. `distilbert` 는 토큰 id 입력이라 `cross_validate.TOKEN_MODELS` 에만 있고 `train.TEXT_MODELS` 에는 **일부러 없다**.
  ⚠️ 새 이미지 모델은 `IMAGE_MODELS` 를 `train.py`·`cross_validate.py` **2곳** 갱신.
- 통계 검증은 `src/eval/cross_validate.py`(5-fold, train/val/test 를 풀로 합쳐 재분할). fold 배정이 (라벨, seed)에만 의존 → 같은 라벨 안에서는 설정 간 paired 비교 성립, `label_fingerprint` 로 정렬 검증.
  - CV 축: `--seed N`(tag `_sN`, 42 는 생략) · `--group-template`(tag `_gtpl`) · `--balance`(tag `_bal`, fold 내부 train 만 언더샘플링) · `--relabel-path-cmdi`(tag `_rlp`) · `--relabel-path-cmdi --original-folds`(tag `_rlpo`, fold 를 원 라벨로 배정해 원 라벨 실행과 짝 비교 가능).
  - **설계 선택용 CV 는 `--exclude-test`**(tag `_sealed`). 기본 동작은 test 까지 합치므로 선택에 쓰면 본 측정이 누수된다.
  - `srbh_4class --fields F1|F2|F3|F3M|F4|UC`(tag `_fF3` 등, F2 는 접미사 없음). ⚠️ 이 CV 는 `srbh_normal_strata.py` 산출 층 CSV 가 없으면 학습 전에 멈춘다(새 기기에서 먼저 실행).
  - `--save-probs` 는 fold 별 val·test softmax 를 풀 절대 인덱스와 함께 `cvprobs_{tag}.npz` 로 남긴다(X2·X7 의 입력). `charcnn_ee` 는 보조 헤드 확률을 `_aux.npz` 로 따로.
  - 중단된 torch CV 는 **같은 명령을 다시 실행하면 끝난 fold 다음부터 이어진다**(조각: `experiments/checkpoints/cv_partial/{tag}/`, 완료되면 자동 삭제, 설정·라벨이 다르면 무시). ⚠️ 학습 코드를 고쳤으면 조각을 먼저 지울 것 — 코드 변경은 감지하지 못한다.
  - ⚠️ `cv_compare.py` 의 t 검정은 **보정 없는 대응 t** → 사전 판정에는 `gate_confirm.corrected_t`(Nadeau–Bengio) + Holm. Holm 은 패턴에 걸린 전 쌍에 보정하므로 사전 고정 쌍만으로 재계산. 라벨 지문이 다른 결과가 섞이면 멈춘다 → `--pattern` 으로 거르고 `--fig-name` 으로 추적 그림 덮어쓰기를 피할 것.
  - ⚠️ 단일 split 은 실행 간 ±0.11pp 흔들림(cuDNN 비결정성) → 우열 주장은 반드시 CV 로. RGB CNN 은 seed 만 바꿔도 표준편차 1.15%p.
- ⚠️ SR-BH 필드 조합은 `srbh_track.FIELD_COMBINATIONS`·`measure_srbh_fields.COMBINATIONS` **2곳**(`tests/test_srbh_track.py` 가 일치 검사).
- ⚠️ 산출물 tag 는 **실험을 가르는 하이퍼파라미터를 전부 반영**해야 함(커밋 5eede2f 사고: RGB 조합이 전부 `_rgb` 로 저장돼 상호 덮어쓰기). 규칙은 `tagging.build_tag` + train.py·cross_validate.py. `_lr` 은 기본값(1e-3)이면 생략.
  ⚠️ **축은 그 조합을 쓸 수 있게 되기 전에 tag 에 넣어둘 것** — 막아둔 조합을 풀 때는 저장 경로 tag 부터 점검(2026-08-02 덮어쓰기 사고).
- ⚠️ 기본 lr=1e-3 은 CNN 기준값 — ViT 는 이 값에서 발산. 아키텍처 간 비교는 lr 을 맞춰서.
- ⚠️ `train.py` 를 `--smoke` 없이 돌리면 지운 그림(`docs/figures/models/`)을 다시 만든다 → 로컬 코드 검증은 `--smoke`.
- 체크포인트가 필요한 스크립트의 로컬 스모크: 스크래치에서 소량 학습한 임시 `.pt` 를 `experiments/checkpoints/` 에 만들고 검증 후 삭제. 장시간 작업 로그는 `experiments/logs/`(gitignore).
- ⚠️ CPU 지연 측정 중 같은 기기에서 pytest·학습을 돌리지 말 것. 후보끼리는 **한 실행 안**(번갈아 측정)의 값만 비교.
- 모든 평가는 `src/eval/metrics.py` 로 일원화. 기준 지표는 Macro-F1. ⚠️ **MCC 는 교수 지시로 완전 제거** — MCC 를 요구하는 코드는 `KeyError` 로 멈춘다.

## 모델 용어 · 캐스케이드 코드
- ⚠️ `제안 CNN` 이라는 이름은 쓰지 말 것(제안 모델과 캐스케이드 1차 부품 두 뜻으로 읽혀 혼동). `RGB CNN`(48×48×3) · `gray CNN` · `얕은 CNN` 으로 부른다.
- ⚠️ `hybrid`(모델)와 `cascade`(배치 구조)는 다른 것.
- `src/models/cascade.py`: 1차 확신도 < τ 인 요청만 2차로. 학습 없음(기존 체크포인트 재사용). τ 는 **val 에서 확정 후 test 에 1회 적용**(`--select match-teacher|budget`). 조기종료 임계값도 같은 원칙(임계값 → τ 순서).
- ⚠️ 조기종료는 **마스킹이 아니라 축소 배치**(eval 모드 BatchNorm 전제, `tests/test_early_exit.py` 고정). 지연은 `measure_latency(sample_idx=...)` 로 무작위 대표 배치를 쓴다.
- 캐스케이드가 줄이는 건 추론 지연뿐, 학습 비용은 합산. 회피 변형이 넘김을 늘리면 지연만 폭증(slowdown) — `run_evasion` 이 `escalation_rate` 기록.

## 실행 환경 (Windows)
- 한글 콘솔(cp949)에서 파이썬 비-ASCII 출력이 깨짐 → Bash 로 파이썬 실행 시 `PYTHONIOENCODING=utf-8` 프리픽스.
- matplotlib 그림 라벨/범례/제목은 ASCII 만(DejaVu Sans 에 Hangul 없음). 한글은 콘솔·JSON 에만.
- **GPU 는 데스크톱 한정**(RTX 4080 SUPER, torch cu124). 노트북은 torch CPU 빌드라 학습 불가 → 착수 시 `torch.cuda.is_available()` 로 기기 확인.
  ⚠️ GPU 는 1대뿐 → 학습은 **순차 실행**. 학습 중 다른 검증은 CPU 강제: Bash `CUDA_VISIBLE_DEVICES=` / PowerShell `$env:CUDA_VISIBLE_DEVICES='-1'`(PowerShell 빈 값 대입은 변수 삭제라 GPU 가 그대로 보인다).
- ⚠️ 백그라운드 파이썬은 stdout 버퍼링 → 진행 추적은 산출 JSON 존재 여부나 `python -u`. 완료 감지는 `until [ -f <산출 JSON> ]; do sleep 20; done`.
- ⚠️ **백그라운드 작업이 "killed" 로 보고돼도 파이썬 자식 프로세스는 살아 있을 수 있다**(2026-07-19 사고). 재실행 전 `Get-CimInstance Win32_Process -Filter "Name='python.exe'"` 로 생존 확인.
- ⚠️ Bash 도구에서 `git show <ref>:<path>` 는 `:` 가 `;` 로 변환돼 실패 → `git diff <a> <b> -- <path>` 사용.
- `nvidia-smi` 는 PATH 에 없음 → `torch.cuda.is_available()` 또는 `Get-CimInstance Win32_VideoController`.
