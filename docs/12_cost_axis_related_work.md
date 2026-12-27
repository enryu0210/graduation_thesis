# Phase 12 부속 — '비용 축' 선행연구 대조 (2026-08-06)

> ℹ️ 이 문서가 가리키는 `docs/01`~`11`·`docs/archive`·옛 그림·옛 보고서는 2026-11-04 정리로 작업 트리에서 지웠다 → 복구 방법은 `docs/DELETED_DOCS.md`.

> 이 문서는 사람이 읽는 **설계·의사결정 기록**입니다.
> 배경: docs/11 §0 이 *"보고 단위는 캐스케이드"* 로 확정한 뒤, **"같은 계열에서 비용 개선을
> 주제로 한 선행연구가 있는가"** 를 조사한 결과.
> **⚠️ `docs/thetics/` 는 `.gitignore` 대상(27행)이라 PDF 는 추적되지 않는다.
> 이 문서가 수집 목록의 유일한 추적본이므로, 논문을 추가하면 여기에도 반드시 적는다.**
> **→ 전체 목록은 §1.3 이다**(§1·§1.1 은 Phase 12 의 비용 축 수집분만 다룬다).
> 2026-08-12 전수 대조에서 **6편이 어느 문서에도 없었다** — gitignore 라 기기를 옮기면
> 사라질 상태였다. §1.3 이 그 상환분이다.

---

## 0. 결론 — 세 줄

1. **비용 개선을 헤드라인으로 삼은 캐스케이드 웹공격 탐지 논문이 이미 존재한다**
   (Tasdemir et al. 2023, SQLi, **20배**). 우리 프레이밍과 거의 같고 배수는 저쪽이 크다.
2. 그러나 **라우팅 철학·표현 이질성·회피 축이 전부 다르다.** 차별화는 유지된다(§2.3).
3. 우리가 "발견"이라 부르던 것 두 개(**F7 비용 기반 공격**, **M1 표현 불일치**)에는
   각각 명확한 선행이 있다(DeepSloth ICLR'21, Feature Squeezing NDSS'18).
   **주장 문구를 낮춰야 한다**(§4). 낮춰도 기여는 남는다.

---

## 1. 이번에 `docs/thetics/` 에 추가한 논문 (7편)

| 파일명 | 서지 | 왜 넣었나 | 충돌/보완하는 우리 축 |
|---|---|---|---|
| `2312.13041v1.pdf` ⭐ | Tasdemir, Khan, Siddiqui, Sezer, Kurugollu, Yengec-Tasdemir, Bolat. *Advancing SQL Injection Detection for High-Speed Data Centers: A Novel Approach Using Cascaded NLP*. arXiv:2312.13041v1, 2023-12-20 (IEEE 투고). QUB + NVIDIA | **가장 가까운 선행.** 웹공격 페이로드 캐스케이드 + 비용 헤드라인 | 🔴 캐스케이드·비용 축 정면 충돌 |
| `mdpi_lightweight_cascade_zeroday.pdf` | Kutlimuratov et al. *A Lightweight Cascade-Based Farmework for Real-Time Zero-Day Attack Detection*. **Computers 2026, 15, 174**. doi:10.3390/computers15030174 (2026-03-08) | 2단 캐스케이드 + 마이크로초 지연·**470k req/s** 헤드라인, CPU-only | 🟠 비용 축 / 🟠 RQ4(암호화 호환) |
| `tiis_two_stage_waf_stacked_ensemble.pdf` | Sevri & Karacan. *Two Stage Deep Learning Based Stacked Ensemble Model for Web Application Security*. **KSII TIIS 16(2):632, 2022**. doi:10.3837/tiis.2022.02.014 | **2단 WAF**, 동기가 명시적으로 *"지연 없이 서비스"* | 🟠 비용 축 (단, 라우팅이 라벨 계층) |
| `deepsloth_2010.02432.pdf` ⭐ | Hong, Kaya, Modoranu, Dumitraş. *A Panda? No, It's a Sloth: Slowdown Attacks on Adaptive Multi-Exit NN Inference*. **ICLR 2021 (Spotlight)** | **F7(비용 기반 공격)의 직접 선행** | 🔴 F7 신규성 |
| `feature_squeezing_ndss2018.pdf` ⭐ | Xu, Evans, Qi. *Feature Squeezing: Detecting Adversarial Examples in DNNs*. **NDSS 2018**. doi:10.14722/ndss.2018.23198 | **M1(표현 불일치 → 이상 신호)의 직접 선행** | 🔴 M1 신규성 |
| `calexnet_earlyexit_calibration_2509.08318.pdf` | Aperstein & Apartsin. *CalexNet: Soft Cascade-Aligned Training and Calibration for Lightweight Early-Exit Branches*. arXiv:2509.08318 | 조기종료 분기의 **캘리브레이션** — F6(게이트 품질) 개선 수단 | 🟢 F6·M4 보완 |
| `p4sdn_ddos_earlyexit_2509.12291.pdf` | Karrakchou, Zniber, Sebbar, Ghogho. *Collaborative P4-SDN DDoS Detection and Mitigation with Early-Exit NNs*. arXiv:2509.12291 | 보안 도메인 조기종료 적용 사례 | 🟠 M4 |
| `cascading_llm_failure_2605.17288.pdf` | Sun, Chen, Li. *When Efficiency Backfires: Cascading LLMs Trigger Cascade Failure under Adversarial Attack*. arXiv:2605.17288, 2026-05 | **캐스케이드 구조가 적대적 공격 하에 붕괴**한다는 최신 사례 | 🟢 F7·F10 논의 보강 |

⭐ = 논문 본문에서 반드시 인용·대조해야 하는 것.

### 1.1 추가 확보 (2026-08-09) — 진행보고서 인용 논문 일괄 수집

`docs/reports/progress/progress_2026-08-08.pdf` 가 인용한 논문을 전수 대조해 **노트북 쪽 `docs/thetics/` 를
데스크톱과 동기화**하면서, §1.2 에 "유료"로 적혀 있던 ACM 2편을 함께 확보했다.

| 파일명 | 서지 | 왜 넣었나 |
|---|---|---|
| `acm_sac2025_earlyexit_ids.pdf` | Simioni, Viegas, Santin, Horhulhack. *An Early Exit Deep Neural Network for Fast Inference Intrusion Detection*. **ACM SAC '25**, pp.730–737. doi:10.1145/3672608.3707974 | **M4 의 직접 선행**(조기종료 IDS) |
| `acm_csur_earlyexit_survey.pdf` | Rahmath P. et al. *Early-Exit Deep Neural Network — A Comprehensive Survey*. **ACM CSUR**. doi:10.1145/3698767 | M4 관련연구 서술의 표준 인용 |

> ⚠️ **"ACM DL 유료"는 더 이상 참이 아니다.** 2026-08-09 확인 시 ACM DL 이 전면 Open Access 로
> 전환돼("ACM is now Open Access" 배너) 두 편 모두 로그인 없이 받혔다. 받는 법:
> `https://dl.acm.org/doi/pdf/<DOI>?download=true` 를 **브라우저로** 열면 즉시 내려받아진다
> (curl 은 봇 차단으로 403 — MDPI 도 동일하므로 브라우저 경로를 쓸 것).
>
> ⚠️ **다만 "curl 403 = 브라우저 필수"는 너무 거친 규칙이다**(2026-09-15 추가). 403 의 원인이
> 두 종류다. UNIR 리포지터리는 User-Agent 만 바꾸면 여전히 403 이지만 `Referer` ·
> `Accept-Language` · `Sec-Fetch-*` · `sec-ch-ua` 까지 채우면 **통과한다**(§1.6.1 에서 실제로 통했다).
> 반면 MDPI 는 Akamai 인터스티셜이라 헤더로는 뚫리지 않는다. → **헤더 보강을 먼저 시도하고,
> 그래도 막히면 브라우저.** 브라우저는 파일을 다운로드 폴더에 떨구므로 옮기는 수고가 따로 든다.

### 1.2 확보 실패 — 수동 다운로드 필요

| 논문 | 사유 | 필요 이유 |
|---|---|---|
| *FastDet: Detecting Encrypted Malicious Traffic Faster via Early Exit*, Springer LNCS 2024, doi:10.1007/978-981-97-0834-5_18 | 유료(OpenAlex `is_oa=false`, 2026-08-09 확인) | M4 + RQ4(암호화) 교차 지점 |
| *Multi-Shield* = Robust image classification with multi-modal LLMs, **Pattern Recognition Letters 2025**, doi:10.1016/j.patrec.2025.04.022 | OA 로 표시되나 ScienceDirect 가 CAPTCHA 로 막음 | M1 의 최신 유사 사례(보조) |

→ 학교 도서관 프록시 또는 브라우저에서 직접 받을 것. **M4 를 포기하면 FastDet 은 불필요**(§4.3).

### 1.3 ⭐ `docs/thetics/` 전체 인벤토리 (20편 — 2026-08-12 전수 대조 18편 + 2026-08-23 Arp et al. 2편)

> ⚠️ **2026-08-24 갱신**: 이 표 이후 **13편이 더 들어왔다 → §1.4.** 현재 총 31편이다
> (20편 중 Arp et al. 2편은 노트북에만 있던 것이라 §1.4 에서 데스크톱에 다시 받았다 — 중복 아님).

⚠️ **§1·§1.1 은 Phase 12 의 '비용 축' 수집분만 적은 것이었다.** 그 앞 Phase 에서 모은 논문은
어느 문서에도 파일명이 없었고, `docs/thetics/` 가 gitignore 대상이라 **기기를 옮기면 조용히
사라질 상태**였다(실제로 6편이 그랬다 — 아래 🆕 표시). 여기서 전수 기록해 상환한다(G5 부분 상환).
**앞으로 논문을 추가하면 이 표에 적는다.**

| 파일명 | 서지 | 논문에서 쓰는 곳 |
|---|---|---|
| 🆕 `2016904.2016908.pdf` ⭐ | Nataraj, Karthikeyan, Jacob, Manjunath. *Malware Images: Visualization and Automatic Classification*. **VizSec 2011**. doi:10.1145/2016904.2016908 | **이미지화 계열의 원점.** 바이트-플롯 = 우리 R 채널(`raw_byte`)의 근거. 마스터 §10 |
| 🆕 `3510003.3510229.pdf` ⭐ | Wu, Zou, Dou, Yang, Xu et al. *VulCNN: An Image-inspired Scalable Vulnerability Detection System*. **ICSE 2022**. doi:10.1145/3510003.3510229 | 소스코드 이미지화 + **채널에 구문 정보**를 넣는 계열 → G 채널(`char_class`) 근거 |
| 🆕 `applsci-15-07163-v2.pdf` | Eroğlu Demirkan & Aydos. *Enhancing Malware Detection via RGB Assembly Visualization and Hybrid Deep Learning Models*. **Appl. Sci. 2025, 15, 7163**. doi:10.3390/app15137163 | "assembly-RGB 의 green 채널에 구문 정보" — `channel_encoders.py` 가 인용하는 그 논문 |
| 🆕 `EBSCO-FullText-2026. 07. 15..pdf` | Tadhani, Vekariya, Sorathiya, Alshathri, El-Shafai. *Securing web applications against XSS and SQLi attacks using a novel deep learning approach*. **Scientific Reports 14:1803 (2024)**. doi:10.1038/s41598-023-48845-4 | **텍스트 기반 웹공격 탐지 비교 대상**(CNN+LSTM 하이브리드). 마스터 §10 |
| 🆕 `technologies-14-00054-v2.pdf` ⭐ | Imani, Joudaki, Bagheri, Arabnia. *Why ROC-AUC Is Misleading for Highly Imbalanced Data: In-Depth Evaluation of MCC, F2-Score, H-Measure, and AUC-Based Metrics*. **Technologies 2026, 14(1), 54**. doi:10.3390/technologies14010054 | **지표 선택(MCC·PR-AUC)의 근거.** docs/07 §1.3 |
| 🆕 `2512.19203v2.pdf` | Thiyagarajan & Williams. *Evaluating MCC for Low-Frequency Cyberattack Detection in Imbalanced Intrusion Detection Data*. **arXiv:2512.19203v2**, 2026-01 | 위 지표 근거의 **침입탐지 도메인 판본**(CSE-CIC-IDS2017). docs/07 §1.3 보강 |
| 🆕 `arp_dos_donts_usenixsec22.pdf` ⭐⭐ | Arp, Quiring, Pendlebury, Warnecke, Pierazzi, Wressnegger, Cavallaro, Rieck. *Dos and Don'ts of Machine Learning in Computer Security*. **USENIX Security 2022** (19p) | **Phase 13 지표 개편의 1차 근거.** P7=bounded AUC(TPR@FPR·pAUC), P8=base rate fallacy(경보부하) + MCC 권고. docs/13 §1.6 |
| 🆕 `arp_pitfalls_cacm2024.pdf` ⭐⭐ | 위 확장판. *Pitfalls in Machine Learning for Computer Security*. **CACM 67(11):104–112, 2024**. doi:10.1145/3643456 (Research Highlights) | 위와 같은 논문의 저널 판 — **심사 대응 시 인용할 쪽**(ACM 대표 매체). docs/13 §1.6 |
| `시그니처 기반 필터링과 2D-CNN을…hybrid.pdf` | (국문) 시그니처 기반 필터링 + 2D-CNN 하이브리드 악성 트래픽 탐지 | 국내 선행. 캐스케이드 구조의 국문 대조 |
| `2312.13041v1.pdf` ⭐ · `mdpi_lightweight_cascade_zeroday.pdf` · `tiis_two_stage_waf_stacked_ensemble.pdf` | §1 표 참조 | 비용 축 캐스케이드 3편 |
| `deepsloth_2010.02432.pdf` ⭐ · `feature_squeezing_ndss2018.pdf` ⭐ | §1 표 참조 | F7·M1 의 직접 선행 |
| `calexnet_…2509.08318.pdf` · `p4sdn_…2509.12291.pdf` · `cascading_llm_failure_2605.17288.pdf` | §1 표 참조 | 조기종료·캐스케이드 붕괴 |
| `acm_sac2025_earlyexit_ids.pdf` · `acm_csur_earlyexit_survey.pdf` | §1.1 표 참조 | M4 의 선행(미채택이지만 관련연구에는 남김) |

> **`docs/reports/papers/` 에 사본이 있는 2편**(`2312.13041v1` · `deepsloth_2010.02432`)은 git 추적 대상이다(옛 5편 중 초안이 인용하지 않는 3편은 2026-11-04 삭제).
> 교수님 제출 묶음으로 복사해 둔 것이고, 커밋해 두면 다른 기기에서 다시 받을 필요가 없다.
> 나머지 13편은 여전히 `docs/thetics/`(gitignore)에만 있으므로 **이 표가 유일한 흔적**이다.

---

### 1.4 추가 확보 (2026-08-24) — Phase 13 지표 역검증에 쓴 논문 14편

docs/13 §1.9~§1.11 의 지표 역검증에서 실제로 대조한 논문이다. **지표 1차 출처**(위)와
**RQ 근접 이웃**(아래)으로 나눈다. ⚠️ 2026-08-23 에 노트북에서 받았다고 기록된 Arp et al. 2편은
**이 기기(데스크톱)에 없었다** — gitignore 라 따라오지 않는다는 것이 또 확인됐다. 이번에 다시 받았다.

| 파일명 | 서지 | 왜 넣었나 |
|---|---|---|
| `arp_dosdonts_usenixsec2022.pdf` ⭐ | Arp et al. *Dos and Don'ts of Machine Learning in Computer Security.* **USENIX Security 2022** (19p) | 현행 지표 체계의 1차 근거(P7 bounded AUC · P8 base rate) |
| `arp_pitfalls_cacm2024.pdf` ⭐ | 같은 저자 확장판. *Pitfalls in ML for Computer Security.* **CACM 67(11):104–112, 2024** | 위의 저널 판(심사 대응용 권위) |
| `axelsson_baserate_ccs1999.pdf` ⭐ | Axelsson. *The Base-Rate Fallacy and its Implications for the Difficulty of Intrusion Detection.* **ACM CCS 1999** (10p) | **경보 부하** 지표 계보의 원점 |
| `naeini_ece_aaai2015.pdf` | Naeini, Cooper, Hauskrecht. *Obtaining Well Calibrated Probabilities Using Bayesian Binning.* **AAAI 2015** | **ECE** 정의의 원점 |
| `guo_calibration_icml2017_1706.04599.pdf` ⭐ | Guo, Pleiss, Sun, Weinberger. *On Calibration of Modern Neural Networks.* **ICML 2017** | ECE·reliability diagram 을 표준으로 만든 논문 |
| `saito_prplot_plosone2015.pdf` ⭐ | Saito & Rehmsmeier. **PLOS ONE 10(3):e0118432, 2015** | **PR-AUC 의 유병률 의존성** 근거(docs/13 §1.10 발견 ①) |
| `calibration_metrics_review_2504.18278.pdf` | *A comprehensive review of classifier probability calibration metrics.* arXiv:2504.18278 (60p, 82개 지표) | ECE 의 한계와 대안(Brier) 검토용 |
| `advsqli_2401.02615.pdf` ⭐ | *AdvSQLi: Generating Adversarial SQL Injections against Real-world WAF-as-a-service.* arXiv:2401.02615 = **IEEE TIFS 게재본** | 🔴 **RQ2 최근접.** ASR 이 통화임을 원문 확인(34회) |
| `wafamole_2001.01952.pdf` | Demetrio et al. *WAF-A-MoLE: Evading WAFs through Adversarial ML.* arXiv:2001.01952 | RQ2 계보의 원점(변이 기반 우회) |
| `caliburn_2605.24696.pdf` ⭐ | *CALIBURN: Operationally Calibrated Streaming IDS with Regime-Dependent Conformal Risk Control.* arXiv:2605.24696 (58p) | 🔴 **경보 예산 α → FP 상한 임계값.** τ 선택의 경쟁 표준 · Brier 사용 |
| `wadbert_2601.21893.pdf` | *WADBERT: Dual-channel Web Attack Detection Based on BERT Models.* arXiv:2601.21893 | 같은 데이터셋(CSIC+SR-BH) 최신 SOTA. **F1 만 보고**함을 원문 확인 |
| `wamm_2512.23610.pdf` | *Enhanced Web Payload Classification Using WAMM.* arXiv:2512.23610 | SR-BH 라벨 노이즈 감사 근거 |
| `davis_goadrich_pr_roc_icml2006.pdf` ⭐ | Davis & Goadrich. *The Relationship Between Precision-Recall and ROC Curves.* **ICML 2006**, pp.233–240 | PR 곡선의 유병률 의존성 원점. ⚠️ 학교 미러는 전부 실패했고 **ACM DL 이 OA 라 `curl -A '<브라우저 UA>' 'dl.acm.org/doi/pdf/10.1145/1143844.1143874?download=true'` 로 받혔다** |
| `uncertainty_ensemble_deepkernel_2410.07725.pdf` | *Towards Trustworthy Web Attack Detection: An Uncertainty-Aware Ensemble Deep Kernel Learning Model.* arXiv:2410.07725 | 웹공격 탐지 + 불확실성. **Macro-F1 + weighted 병기**를 원문 확인 |

⭐ = 논문 본문에서 반드시 인용해야 하는 것.

**확보 실패 (재시도 대상)**

| 논문 | 사유 | 대안 |
|---|---|---|
| MDPI *Electronics* 14(21):4172 (멀티라벨 WAF) | Akamai 403 — curl·Chrome 헤드리스 모두 차단 | 브라우저 수동 다운로드 |
| RiskGate-IDS (**IJCIP 2026**, pii S187454822600048X) · E-WebGuard (**C&S 148, 2025**) | Elsevier 유료 | ⚠️ **원문 미확인 → 이 논문들을 근거로 단정 금지**(docs/13 §1.11 바) |
| *Towards Better-Calibrated ML Models for NIDS* (**IEEE WiMob 2025**, 11257482) | IEEE 유료 | 동상 |
| McClish. *Analyzing a portion of the ROC curve.* **Med Decis Making 9(3), 1989** | 유료 | pAUC 부록 강등 시 인용 부담도 사라짐 |

### 1.5 ⭐ 주제별 폴더 구조 (2026-08-24 재편) — 파일 경로의 기준

논문이 32편으로 늘어 한 폴더에서 찾기 어려워졌다. **기능·역할별 5개 폴더**로 나눴다.
⚠️ **§1~§1.4 표의 파일명 앞에는 아래 폴더가 붙는다.**

| 폴더 | 무엇을 모았나 | 편수 | 대표 논문 |
|---|---|---|---|
| `01_평가지표_방법론/` | **어떤 지표로 평가할 것인가**의 근거 — 보안 ML 평가 방법론 · 불균형 지표 · 교정(calibration) | 11 | Arp et al.(USENIX Sec'22 / CACM'24) · Axelsson(CCS'99) · Guo(ICML'17) · Saito(PLOS ONE'15) · Davis & Goadrich(ICML'06) · CALIBURN |
| `02_캐스케이드_조기종료_비용/` | **2단 구조·조기종료로 추론 비용을 줄이는 계열** — 제안 모델의 직접 선행 | 9 | Tasdemir(arXiv:2312.13041) · MDPI 경량 캐스케이드 · TIIS 2단 WAF · CalexNet · ACM SAC'25 · ACM CSUR 서베이 |
| `03_회피공격_방어/` | **탐지 우회 공격과 방어** (연구 질문 2·3) | 4 | AdvSQLi(IEEE TIFS) · WAF-A-MoLE · DeepSloth(ICLR'21) · Feature Squeezing(NDSS'18) |
| `04_이미지화_표현/` | **바이트를 이미지로 바꿔 분류하는 계열** — 제안 표현의 근거 | 4 | Nataraj(VizSec'11, 이미지화의 원점) · VulCNN(ICSE'22) · Appl.Sci. RGB assembly · fileless malware 이미지화 |
| `05_웹공격탐지_데이터셋/` | **웹공격 탐지 모델·데이터셋 최신 대조 대상** | 4 | WADBERT · WAMM · Uncertainty-Aware Ensemble · Sci.Rep. XSS/SQLi |
| `06_게이트_라우팅_지연/` (2026-10-04 신설) | **넘김 규칙(게이트)·학습형 라우터·배포 지연 측정** — 3기 두 축의 직접 선행. 목록은 §1.7 | 13 | Jitkrittum(NeurIPS'23) · Wang(ICLR'22) · Kag(ICLR'23) · Enomoto(AAAI'21) · MLPerf(ISCA'20) |

**분류가 애매해 판단이 필요했던 것 2건** (다음에 찾을 때 헤매지 않도록 남긴다)

- **CALIBURN** → `01`. 스트리밍 IDS 논문이라 `02` 도 가능하나, **우리가 쓰는 지점이 지표**다
  (Brier 사용례 + 경보 예산 α → FP 상한 임계값). 캐스케이드 τ 선택의 경쟁 표준으로도 인용한다.
- **CalexNet** → `02`. 교정 논문이지만 대상이 **조기종료 분기**라 캐스케이드 도메인 판본으로 쓴다.

> ⚠️ `docs/thetics/README.md` 에 같은 표를 두었으나 **그 파일도 gitignore 대상**이다(편의용 사본).
> 기기를 옮기면 사라지므로 **이 절이 유일한 추적본**이다.

### 1.6 ⚠️ 누락분 상환 (2026-09-15) — **데이터셋 원 논문 2편이 어느 표에도 없었다**

docs/13 §6 의 인용 문헌 15편을 §1~§1.5 와 전수 대조한 결과, **2편이 수집 목록에서 빠져 있었다.**
하필 **주 데이터셋과 외부 검증셋의 원 논문**이라 논문 §데이터셋 절에서 반드시 인용해야 하는 것들이다.
§1.3 이 상환했던 것과 **같은 종류의 누락**이 다시 일어난 셈이다(지표 논문은 꼼꼼히 적으면서
데이터셋 논문은 "당연히 아는 것"으로 여겨 표에 안 적는 패턴).

| 서지 | 우리 논문에서 쓰는 곳 | 폴더 |
|---|---|---|
| **Sureda Riera, Bermejo Higuera, Bermejo Higuera, Martínez Herraiz, Sicilia Montalvo.** *A new multi-label dataset for Web attacks CAPEC classification using machine learning techniques.* **Computers & Security 120:102788, 2022.** doi:10.1016/j.cose.2022.102788 | ⭐ **주 데이터셋 SR-BH 2020 의 원 논문.** docs/13 §2.2 채택 근거 · §2.5 CAPEC→4클래스 매핑의 출처 · §2.6 라벨 노이즈 논의의 전제 | `srbh2020_riera2022_capec_dataset.pdf` |
| **Lucz, Forstner.** *A Thirty-Day Dataset of Malicious HTTP Requests Blocked by OWASP ModSecurity on a Production Web Server.* **Data 10(11):186, 2025.** doi:10.3390/data10110186 | **외부 시간축 검증셋(Data 2025)의 원 논문.** docs/13 §2.3 채택 근거 · 일반화 주장의 유일한 외부 근거 | `data2025_lucz_forstner_modsec_30day.pdf` |

**나머지 13편은 등재돼 있음을 확인했다** — Arp et al. 2편 · Axelsson · Naeini · Guo ·
Davis & Goadrich · Saito · CALIBURN · AdvSQLi · WADBERT · WAMM 은 §1.4 에, McClish ·
RiskGate-IDS · E-WebGuard 는 §1.4 "확보 실패" 표에 각각 있다.

**⚠️ 이 머신(노트북)의 `docs/thetics/` 실측 (2026-09-15)** — §1.4 의 경고가 또 사실로 확인됐다.

```
docs/thetics/ 에 실제로 있는 파일 : 18편, 주제별 5개 폴더 없음(평면 구조)
→ §1.4 가 2026-08-24 데스크톱에서 받은 14편과 §1.5 의 폴더 재편이 통째로 없다
```

즉 **§1.5 의 폴더 구조는 데스크톱에만 존재한다.** 이 문서를 보고 `01_평가지표_방법론/` 같은
경로를 찾으면 노트북에서는 헛수고다. 두 데이터셋 원 논문은 **같은 날 노트북에 확보했다**(§1.6.1)
— 평면 구조라 `docs/thetics/` 바로 아래 둔다.

**해야 할 것**
- [x] Riera et al. 2022 PDF 확보 → **완료(2026-09-15, §1.6.1)**. "Elsevier 유료" 예상은 **틀렸다**
- [x] Lucz & Forstner 2025 PDF 확보 → **완료(2026-09-15, §1.6.1)**. curl 차단 예상은 **맞았다**
- [ ] 두 편을 **데스크톱에도** 둘 것 — `docs/thetics/` 는 미추적이라 커밋으로 옮겨지지 않는다.
      URL 은 §1.6.1 에 적어 두었다

---

### 1.6.1 두 편 확보 완료 (2026-09-15, 노트북) — 예상이 반씩 빗나갔다

| 파일명 (`docs/thetics/` 바로 아래, 평면) | 쪽수 / 크기 | 경로 |
|---|---|---|
| `srbh2020_riera2022_capec_dataset.pdf` | 18p / 3,157,849 B | UNIR 기관 리포지터리 **오픈액세스** |
| `data2025_lucz_forstner_modsec_30day.pdf` | 11p / 234,732 B | MDPI(CC BY 4.0), **브라우저로** 수령 |

```
# Riera 2022 — 학교 프록시 불필요. 아래 직링크에 전문이 공개돼 있다
https://reunir.unir.net/handle/123456789/14058
https://reunir.unir.net/bitstream/handle/123456789/14058/new_multi-label_dataset.pdf?sequence=2&isAllowed=y

# Lucz & Forstner 2025 — 논문 페이지에서 Download ▾ → Download PDF
https://www.mdpi.com/2306-5729/10/11/186
```

- **Riera 는 유료가 아니었다.** C&S(Elsevier)라 유료로 단정했으나 저자 소속 UNIR 의 리포지터리에
  전문이 있었다. → **Elsevier·Springer 라도 저자 소속 기관 리포지터리를 먼저 볼 것.**
- **Lucz 는 예상대로 curl 로 못 받았다.** MDPI 는 Akamai 인터스티셜(`bm-verify` 리다이렉트
  HTML 1,432 B)을 돌려준다. 헤더를 아무리 채워도 뚫리지 않아 브라우저가 유일한 경로다.

**⚠️ 원문을 열어보니 서지가 틀려 있었다 — 등재와 확보는 다른 일이다**

등재 당시 저자를 `Riera, Català, et al.` 로 적었는데 **Català 라는 저자는 없다.** 원문 1쪽의
저자는 Tomás **Sureda Riera** · Juan-Ramón **Bermejo Higuera** · Javier **Bermejo Higuera** ·
José-Javier **Martínez Herraiz** · Juan-Antonio **Sicilia Montalvo** 5인이다.
docs/13 §2.2 와 CURRENT_BASELINE §5.2 는 **처음부터 맞게** 적혀 있었고, 틀린 곳은 위 표 한 줄뿐이었다.

> **교훈** : PDF 를 받기 전에 등재한 서지는 **받은 뒤 원문 1쪽과 대조한다.** 2차 자료(검색 결과·
> 다른 논문의 참고문헌)에서 옮겨 적으면 저자명이 조용히 섞인다. §1.6 이 "등재 누락"을 상환하면서
> 정작 **등재한 내용 자체는 검증하지 않았다** — 같은 표에서 두 번째 결함이 나온 셈이다.

⚠️ 제1저자 성은 스페인식 복성 **Sureda Riera** 다. 약식 인용은 `Sureda Riera et al.` 가 정확하지만
현행 문서 전체가 `Riera et al.` 로 통일돼 있어 **그대로 둔다** — 혼용만 하지 말 것.

---

### 1.7 추가 확보 (2026-10-04) — 3기 두 축(게이트·배포 지연) 선행 13편 · 폴더 `06_게이트_라우팅_지연/`

docs/14 가 연구 초점을 "캐스케이드의 넘김 판단(G)"과 "배포 조건별 속도·정확도 교환(T)"으로 좁히면서,
기존 수집본에는 **넘김 규칙 자체를 다룬 기계학습 쪽 문헌이 한 편도 없었다**(02 폴더는 전부 보안·조기종료 응용).
그 빈자리를 채운 13편이다. 모두 arXiv 에서 받았고(Kag 은 NSF PAR), **받은 뒤 원문 1쪽의 제목·저자와 대조했다**(§1.6.1 교훈).
학회명은 arXiv 메타데이터의 comment 또는 학회 페이지로 확인했다. 확인되지 않은 것은 arXiv 로만 적는다.

| 파일명 (`06_게이트_라우팅_지연/`) | 서지 | 이 논문에서 가져오는 것 | 쓰는 곳 |
|---|---|---|---|
| `jitkrittum_cascade_deferral_neurips2023_2307.02764.pdf` ⭐ | Jitkrittum, Gupta, Menon, Narasimhan, Rawat, Kumar. *When Does Confidence-Based Cascade Deferral Suffice?* **NeurIPS 2023** | 최적 넘김 규칙은 r*(x)=1[η_h2(x) − η_h1(x) > c] — 1차 확신도만 보는 규칙은 2차의 정오를 모른다. 확신도 넘김이 무너지는 조건 3개: (i) 2차가 일부 입력에만 강한 전문가, (ii) 라벨 노이즈, (iii) 분포 이동. 사후 규칙 Diff-01 · Diff-Prob · MaxProb 제안 | **G3 설계의 직접 근거**(학습형 라우터의 타깃을 Diff-01 로) · G1 이 실패할 때의 해석 틀 · G4 |
| `gupta_lm_cascades_iclr2024_2404.10136.pdf` | Gupta, Narasimhan, Jitkrittum, Rawat, Menon, Kumar. *Language Model Cascades: Token-level Uncertainty and Beyond.* **ICLR 2024** | 분류 캐스케이드에서는 확신도 넘김이 이론·실무 모두 기본값이라는 정리. 생성 모델에서는 학습한 사후 넘김 규칙이 단순 집계를 이긴다 | 관련연구 서술(분류 vs 생성의 구분) |
| `wang_wisdom_of_committees_iclr2022_2012.01988.pdf` | Wang, Kondratyuk, Christiansen, Kitani, Alon(Movshovitz-Attias), Eban. *Wisdom of Committees: An Overlooked Approach to Faster and More Accurate Models.* **ICLR 2022** | 사전학습 모델을 확신도 임계값으로 잇기만 한 캐스케이드가 같은 정확도에서 EfficientNet-B7 대비 5.4배, ViT-L-384 대비 2.3배 빠르다 | T1 배수의 비교 맥락(**기준 모델이 달라 직접 비교 불가** — 마스터 §11 규칙대로 병기만) |
| `kag_selective_query_iclr2023.pdf` | Kag, Fedorov, Gangrade, Whatmough, Saligrama. *Efficient Edge Inference by Selective Query.* **ICLR 2023** | 엣지 모델 + 라우터를 함께 학습해 "클라우드가 맞힐 어려운 예제"만 보낸다. 정답 라벨이 없는 라우팅 타깃에 대리 감독(proxy supervision)을 쓴다. 지연 조건별로 결과를 보고 | G3(라우터 학습 타깃) · T2(지연 조건별 보고 방식) |
| `enomoto_learning_to_cascade_2021_2104.09286.pdf` | Enomoto, Eda. *Learning to Cascade: Confidence Calibration for Improving the Accuracy and Computational Cost of Cascade Inference Systems.* **AAAI 2021** | 기존 교정 기법을 캐스케이드에 그대로 쓰면 **오히려 나빠지는 경우가 있다** → 교정 손실을 캐스케이드 목적에 맞춰 함께 학습 | docs/13 §4.1.3 의 "온도 스케일링만으로는 순위가 안 바뀐다" 정정의 외부 근거 · G1 해석 |
| `hendrycks_msp_baseline_iclr2017_1610.02136.pdf` | Hendrycks, Gimpel. *A Baseline for Detecting Misclassified and Out-of-Distribution Examples in Neural Networks.* **ICLR 2017** | 최대 softmax 확률(MSP)이 오분류 탐지의 기준선 | 현행 게이트 신호 `msp` 의 출처 |
| `geifman_selective_classification_nips2017_1705.08500.pdf` | Geifman, El-Yaniv. *Selective Classification for Deep Neural Networks.* **NIPS 2017** | 기각(reject) 옵션과 위험–커버리지 교환. 원하는 위험 수준을 맞추는 임계값을 학습 데이터에서 고정 | 넘김 예산 곡선의 개념적 짝(넘김 = 1차의 기각) |
| `madras_learning_to_defer_neurips2018_1711.06664.pdf` | Madras, Pitassi, Zemel. *Predict Responsibly: Improving Fairness and Accuracy by Learning to Defer.* **NeurIPS 2018** | 기각 학습을 "뒤의 결정자를 고려한 넘김"으로 일반화(learning to defer) | G3 이론 배경 |
| `mozannar_consistent_l2d_icml2020_2006.01862.pdf` | Mozannar, Sontag. *Consistent Estimators for Learning to Defer to an Expert.* **ICML 2020** | 넘김 학습을 비용 민감 학습으로 환원한 일관 대리 손실 | G3 이론 배경(우리는 사후 라우터라 손실은 쓰지 않는다) |
| `chen_frugalgpt_2023_2305.05176.pdf` | Chen, Zaharia, Zou. *FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance.* arXiv:2305.05176, 2023 (학회·저널 미확인) | LLM 캐스케이드 + 학습한 점수 함수로 넘김 결정. 최고 단일 모델 성능을 최대 98% 비용 절감으로 | 관련연구(비용 헤드라인의 타 분야 사례) |
| `teerapittayanon_branchynet_icpr2016_1709.01686.pdf` | Teerapittayanon, McDanel, Kung. *BranchyNet: Fast Inference via Early Exiting from Deep Neural Networks.* ICPR 2016 (arXiv 메타데이터에 학회 표기 없음) | 조기종료 원형. 보조 분기의 확신도(엔트로피)로 종료 | M4(`cnn_ee`) 의 원형 인용 |
| `reddi_mlperf_inference_isca2020_1911.02549.pdf` | Reddi et al. *MLPerf Inference Benchmark.* **ISCA 2020** | 추론 성능은 시나리오(single-stream · multistream · server · offline)마다 크게 달라진다. single-stream = 질의 크기 1, 응답성이 중요한 클라이언트 | **T2 헤드라인 조건(CPU·배치 1)의 근거** |
| `ovadia_uncertainty_shift_neurips2019_1906.02530.pdf` | Ovadia et al. *Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift.* **NeurIPS 2019** | 분포 이동 아래에서는 사후 교정(온도 스케일링 등)이 부족하다 | G4(τ 이식성) · H-E5-2 의 사전 예상 |

**이 묶음이 우리 실험에 주는 것 — 세 가지**

1. **G 축의 질문은 이미 일반 ML 에서 정식화돼 있다.** Jitkrittum et al. 2023 이 "확신도 넘김이 언제 충분한가"를 직접 다뤘다.
   그래서 우리 기여를 "넘김 규칙 개선"이라고 넓게 쓰면 안 되고, **표현이 다른 두 탐지기(이미지 CNN → 바이트 시퀀스 char-CNN)를 잇는 보안 캐스케이드에서
   그 조건이 성립하는지**를 실측하는 것으로 좁혀야 한다. 2차 char-CNN 은 클래스 단위 전문가는 아니지만, 1차와 입력 표현이 달라
   **틀리는 샘플이 다르다**(2기 상보성 분석). 이것은 그들의 조건 (i) "2차의 오류 확률이 샘플마다 크게 다르다"에 가깝다. G3 의 근거가 여기서 나온다.
2. **G3 학습형 라우터의 타깃은 새로 만들 필요가 없다.** Diff-01(=1[2차 정답] − 1[1차 정답])을 회귀하는 사후 모델을 그대로 가져오고,
   학습 데이터 누수만 우리 원칙(val 을 다시 쪼갠다, docs/14 §4)대로 막는다.
3. **T2 헤드라인 조건을 CPU·배치 1 로 고정한 근거**가 MLPerf 의 single-stream 시나리오다(docs/14 §8.1).
   Wang et al. 2022 의 5.4배는 FLOPs·ImageNet·EfficientNet 기준이라 우리 배수와 나란히 쓰되 직접 비교하지 않는다.

### 1.8 G6 넘김 점수의 출처 5편 (2026-10-07) — ⚠️ PDF 미확보, 서지만 기록

G6(docs/14 §8.14·§8.15)은 점수를 새로 만들지 않고 아래 문헌의 정의를 그대로 가져왔다(사후 설계 방지).
**PDF 는 아직 `docs/thetics/` 에 받지 않았다** — 논문에 인용하기 전에 원문을 받아 1쪽 제목·저자와 대조할 것(§1.6.1 교훈). 받으면 `06_게이트_라우팅_지연/` 에 넣는다.

| 서지 | 가져온 것 | 쓰는 곳 |
|---|---|---|
| Lee, Lee, Lee, Shin. *A Simple Unified Framework for Detecting Out-of-Distribution Samples and Adversarial Attacks.* **NeurIPS 2018** (arXiv:1807.03888) | 클래스 평균·공유 공분산 Mahalanobis 거리(`maha`). 입력 전처리·층 앙상블은 비용 때문에 쓰지 않음 | G6 점수 정의 |
| Ren, Fort, Liu, Roy, Padhy, Lakshminarayanan. *A Simple Fix to Mahalanobis Distance for Improving Near-OOD Detection.* arXiv:2106.09022, 2021 (ICML 2021 UDL 워크숍) | 배경 단일 가우시안을 뺀 Relative Mahalanobis(`rmaha`) | G6 점수 정의 |
| Sun, Ming, Zhu, Li. *Out-of-Distribution Detection with Deep Nearest Neighbors.* **ICML 2022** (arXiv:2204.06507) | L2 정규화 표현의 k 번째 최근접 거리(`knn`, k=50) | G6 점수 정의 |
| Jiang, Kim, Guan, Gupta. *To Trust Or Not To Trust A Classifier.* **NeurIPS 2018** (arXiv:1805.11783) | Trust Score = 예측 외 클래스 최근접 / 예측 클래스 최근접(`trust`) | G6 점수 정의 · 오답 탐지 해석 |
| Jaeger, Lüth, Klein, Bungert. *A Call to Reflect on Evaluation Practices for Failure Detection in Image Classification.* **ICLR 2023** (arXiv:2211.15259) | 오분류 탐지에서는 MSP 가 대부분의 OOD 점수보다 강하다 | **G6 음성 결과의 선행 근거**(§8.15 해석) |

### 1.8.1 SR-BH 라벨 오류 선행 연구 (2026-12-27) — ⚠️ PDF 미확보, 대조 결과는 `docs/paper_write/PRIOR_WORK_OVERLAP_2026-12-27.md`

| 서지 | 쓰임 | 확인 수준 |
|---|---|---|
| Bitussi, Doriguzzi-Corin. *X-WAD.* arXiv:2608.27172, iAIMS 2026 | 우리 Normal 보정 8,711행을 모두 포함하는 선행 재라벨 → 필수 인용 | 본문·코드·행 목록 |
| Abotsi 외. *SC-SecMHAD.* SSRN 7321283 (*Computer Networks* 투고) | Normal 서명 필터, OS 명령 22,746건 전부 경로 | 코드·분할 목록. 논문 본문 미열람 |
| Cujbă, Chiru, Bica, Tiţă. *An Adaptive Rule-Based Engine for Application-Layer Security.* Applied Sciences 16(11):5220, 2026. doi:10.3390/app16115220 | SR-BH 의 SQLi 라벨 오류를 먼저 지적 → 필수 인용 | §7.7 발췌 |

### 1.9 문헌 비교 그림에 쓴 "유사 연구 최고 수치"의 출처 (2026-10-11) — 원문 표에서 직접 읽은 값

교수 기준("가장 좋은 유사 연구 대비 정확도–속도 그래프에서 위")을 적용하려고 유사 연구가 **보고한 최고 수치**를 원문 표에서 다시 읽었다(요약·2차 인용이 아니라 본문 표).
그림은 `docs/figures/cascade/literature_comparison_srbh_4class.png`(`src/eval/literature_compare.py`), 해석은 docs/14 §8.26.
⚠️ 아래 값은 데이터·클래스 수·하드웨어가 서로 달라 **나란히 놓을 수는 있어도 직접 비교는 안 된다.** 같은 축의 비교는 같은 데이터·같은 기기에서 재구현한 값(E3)으로만 한다.

| 서지 | 데이터·과제 | 보고된 최고 수치(원문 위치) | 지연 | 비고 |
|---|---|---|---|---|
| Tasdemir 등. arXiv:2312.13041 (§1 의 `2312.13041v1.pdf`) | SQL 주입 이진, 30,609건 | 1차 PassiveAggressive F1 0.9975 · BERT F1 0.9983 · **캐스케이드 정확도 0.9986 / F1 0.9981**(Table 5·6) | 0.0003 / 2.0439 / **0.0988 ms**(A100 GPU, 식 14, 공격 비율 3.3%) | 캐스케이드 구조의 직접 선행. 약 20배 |
| Osama 등. *Enhanced Web Payload Classification Using WAMM.* arXiv:2512.23610 (§1.4) | **SR-BH 2020**(우리와 같은 데이터), 다중 클래스 | 원본: **XGBoost 정확도 99.25% / Macro-F1 96.77%**. 중복 제거본: XGBoost 99.01% / 97.05%. 딥러닝은 BiLSTM 77.11 · CNN-BiLSTM 75.22 · DistilBERT 85.47(Macro-F1, Table VI) | XGBoost **0.071 / 0.061 ms**, BiLSTM 0.713, DistilBERT 14.423(8 vCPU) | 같은 데이터에서 지연을 보고한 유일한 연구. 클래스 구성(원 13종)이 우리 4분류와 다르다. 📌 **DistilBERT 는 같은 fold 로 재구현했다**(E10·E12, docs/14 §8.34·§8.37): 4분류·512 토큰 Macro-F1 **0.9914**(seed 42)·0.9947(seed 43), 원 설정 128 토큰 0.9718·0.9777. 보고값 0.8547 과의 큰 차이는 클래스 구성(13종 vs 4분류) 차이로 읽고 직접 비교하지 않는다 |
| Luo 등. *WADBERT.* arXiv:2601.21893 (§1.4) | SR-BH 2020 이진 | 정확도 99.32% / **F1 99.50%** | **보고 없음** | 정확도 축의 최고점. 속도 축에 놓을 수 없다 |
| **Bitussi, Doriguzzi-Corin. *X-WAD: eXplainable Web Anomaly Detection.* arXiv:2608.27172 (iAIMS 2026 게재 예정본)** ⚠️ PDF 미확보(임시 내려받아 정독만, `docs/thetics/` 에 없음) | SR-BH 2020, 정상만 학습하는 준지도 이상 탐지(이진) | 원 라벨 F1 86.16% / 91.31% → **재라벨본(SR-BH2020-fix) F1 98.29% / 98.84%** | 보고 없음 | ⭐ **데이터의 약 13.8% 가 오라벨**이라고 독립적으로 보고 — 우리 꼬리 라벨 감사(docs/14 §8.10, 1인 판정)의 외부 근거. 2인 감사(T8)를 못 한 한계의 보완 인용 |
| Kutlimuratov 등. Computers 2026, 15(3):174 (§1 의 `mdpi_lightweight_cascade_zeroday.pdf`) | UNSW-NB15(흐름 특징), 캐스케이드 | 정확도 94.81%(F1 미보고, Table 9) | 0.0036 ms | 웹 페이로드가 아니라 흐름 특징 — 위치 참고용 |

- 찾았지만 비교 대상에서 뺀 것: Alboushy 등 arXiv:2605.13337(과제·지표가 달라 같은 평면에 놓을 수 없음), Simioni 등 ACM SAC'25(조기 종료 IDS, 흐름 데이터), Sevri & Karacan 2022(지연 미보고), Wang 등 ICLR'22(ImageNet·FLOPs).
- ⚠️ WAMM 의 XGBoost 는 **재구현하지 않았다**(이 기기에 `xgboost` 없음, 새 의존성 추가는 하지 않았다). 같은 데이터 재구현은 같은 계열의 선형 n-gram 1차 두 가지(E3)로 대신했고, 그 한계를 §8.26 에 적는다.

---

## 2. ⭐ Tasdemir et al. 2023 정독 결과 — 가장 중요

### 2.1 그쪽이 한 것

- **구조**: Viola-Jones 캐스케이드에서 착안. 1차 **Passive Aggressive Classifier**(TF-IDF 계열
  고전 ML) → 2차 **BERT-Electra base**.
- **라우팅**: 1차를 **양성 가중치 ×1000** 으로 학습해 재현율을 극단으로 올리고
  (**recall 0.9973, FPR 0.0157**), 결정함수 **임계값 −0.3** 으로 "조금이라도 의심스러운" 것을
  전부 양성 판정. **양성 판정된 것만** 2차로 넘겨 오탐을 걷어낸다.
- **에스컬레이션 비율**: OWASP A3 사전확률 p(C=1)≈3.3% 를 대입해 **p(D=1) ≈ 4.8%** 로 추정
  (우리 대표 운영점 7.99% 와 같은 자릿수).
- **성능**: accuracy **99.86%**, F1 **0.9981**, transformer 단독 대비 **20배** 빠름.
- **새 지표 `F1 Efficiency (FE)`**: F1 과 정규화 추론시간의 **가중평균**(가중치 α).
  α=1.00 / 0.98 두 시나리오로 35개 방법을 재랭킹 — α 를 조금만 낮춰도 transformer 계열이
  하위로 밀린다는 걸 보인다. **원문 정의는 §IV-A Eq.5 — 전문과 해석은 §4.4 에 옮겨 적었다.**
- **평가**: SQLi **이진**, SQL 문장 3만+ 건, A100 GPU(Colab), 10회 반복 평균.

### 2.2 그쪽이 **하지 않은** 것 (본문 전수 검색으로 확인)

- ❌ **회피·난독화·적대적 실험 전무.** `obfusc|evasi|adversar|bypass` 전수 검색 결과 실질 언급 0.
- ❌ **확신도(불확실성) 기반 라우팅 아님.** 클래스 기반(양성이면 승급)이다.
- ❌ **연속 운영점 곡선 없음.** FE 는 *방법들을 비교*하는 지표이지, 한 시스템의
  정확도–비용 곡선을 그리는 장치가 아니다. 고정 운영점 1개만 보고한다.
- ❌ 다중 클래스 아님(SQLi 이진), 유의성 검정 없음, 게이트 품질(oracle 격차) 분석 없음.

### 2.3 우리와의 대조표 — 이 표가 차별화의 근거다

| 축 | Tasdemir 2023 | 본 연구 |
|---|---|---|
| 1차/2차 **표현** | 텍스트 → 텍스트 (동종) | **이미지 → 텍스트 (이종)** ⭐ |
| 라우팅 기준 | **예측 클래스**(양성이면 승급) | **예측 불확실성**(max softmax < τ) |
| 운영점 | 고정 1개 | **τ 스윕 연속 곡선**, 양 끝점이 두 단독 모델로 수렴(단위 테스트로 고정) ⭐ |
| 과제 | SQLi 이진 | SQLi/XSS/CmdI/Normal **4-class** |
| 게이트 품질 | 미분석 | **oracle 대비 14.8배 과잉** 정량화 ⭐ |
| 회피 강건성 | 없음 | RQ2/RQ3 전 축 ⭐ |
| 통계 검정 | 없음 | 5-fold CV + Holm 보정 |
| 속도 배수 | 20× (vs BERT) | 5.07× (vs char-CNN) |

> ⚠️ **배수를 직접 비교하지 말 것.** 2차 기준 모델이 다르다(BERT vs char-CNN). BERT 가
> 훨씬 무거우므로 분모가 커서 배수가 크게 나온다. 논문에서 "우리가 5.07배라 저쪽 20배보다
> 못하다"는 식의 서술도, 그 반대도 성립하지 않는다. **기준 모델을 명시**해 병기한다.

### 2.4 라우팅 차이가 만드는 실질적 귀결 (F7 과 연결)

Tasdemir 방식은 **공격처럼 보이는 트래픽을 보내면 그대로 2차가 호출**된다 →
비용 기반 공격에 **구조적으로 더 취약**하다(공격자가 확신도를 조작할 필요조차 없다).
우리 확신도 게이트는 공격자가 **1차의 확신도를 떨어뜨려야** 하므로 한 단계 더 어렵다.
그럼에도 우리는 problem-space 변형만으로 **2.17배**를 달성했다(F7).

→ **논문 서술 방향**: *"클래스 기반 라우팅과 불확실성 기반 라우팅은 비용 공격면의 크기가
다르며, 후자가 더 좁지만 0 은 아니다"* 로 쓰면 대조와 발견이 한 문단에 들어간다.

---

## 3. 나머지 근접 선행 요점

### 3.1 Kutlimuratov et al. 2026 (Computers 15, 174)

- 흐름/통계 메타데이터만 사용 → **페이로드를 안 본다 → 암호화 트래픽 호환**을 장점으로 내세움.
- CSIC 2012(HTTP), UNSW-NB15, CSE-CIC-IDS2018. **공격 유형 분리 프로토콜**(테스트 공격 유형을
  학습에서 완전 배제)로 zero-day 평가.
- 0.002~0.006 ms, **470k req/s**, 메모리 6.2MB 미만, **GPU 없이**.

**우리에게 주는 함의 2가지**
1. 🔴 **RQ4 서술을 조정해야 한다.** 우리 RQ4 는 *"암호화되면 내용 기반 탐지가 붕괴하므로 신호가
   흐름으로 이동한다"* 인데, 이 논문은 **처음부터 흐름 메타데이터만** 쓴다. 즉 "흐름으로 가야
   한다"는 우리 결론의 **도착지에 이미 사람이 있다.** 우리 기여는 *도착지*가 아니라
   **"경계가 어디인지 정량 증명"**(F12: 고정키 XOR F1 0.9445 유지 → AES 0.3965 붕괴,
   즉 엔트로피가 아니라 키 랜덤화가 원인)임을 더 분명히 써야 한다.
2. 🟢 그들의 **공격 유형 분리 프로토콜**은 우리 S-A(변형 계열 held-out)와 같은 정신이다.
   docs/10 §6 의 S-0/S-A 설계를 **문헌 근거로 뒷받침**할 수 있다.

### 3.2 Sevri & Karacan 2022 (KSII TIIS 16(2))

- 1차 정상/비정상 → **2차에서만 공격 유형 분류**. 동기가 명시적으로 *"clients' requests can be
  served without time delay"*.
- **라우팅이 라벨 계층(binary→multiclass)** 이라 우리 τ 게이트와 메커니즘이 다르다.
  다만 **"비용 때문에 2단으로 나눈다"는 동기는 동일**하므로 관련연구에서 반드시 언급.
- 자체 데이터셋 **GAZIHTTP** 구축(97.43%) + ECML-PKDD(94.77%).

---

## 4. 이 조사가 요구하는 **주장 수정** — 반드시 반영

### 4.1 F7(비용 기반 공격) — "발견" → "도메인 이전"

DeepSloth(ICLR'21)가 이미 입력 적응형 네트워크에서 **지연 1.5~5배 증폭**, 적대적 학습으로
방어 제한적임을 보였다. 우리 2.17배는 그 범위 안이다.

- ❌ 쓰면 안 되는 말: "새로운 공격면을 발견했다"
- ✅ 쓸 말: *"DeepSloth 가 보인 slowdown 공격이 웹공격 탐지 캐스케이드에서도 성립함을 실측했다.
  단 DeepSloth 는 픽셀 단위 gradient 교란(feature-space, 화이트박스)인 반면, 본 연구는
  **실제로 동작하는 페이로드 변형(problem-space)** 만으로 같은 효과를 냈다 — 즉 모델 접근 없이
  가능하다."*

→ **이 재서술이 오히려 더 강하다.** 실전 WAF 우회 기법(주석 삽입·URL 인코딩)만으로 성립하므로.

### 4.2 M1(표현 불일치) — "새 발상" → "구조적 무상화"

Feature Squeezing(NDSS'18)이 **원본 vs 압축 입력의 예측 불일치**로 적대적 예제를 탐지한다.
메커니즘이 동일하다.

- ❌ "표현 불일치를 이상 신호로 쓰는 것은 새롭다"
- ✅ 세 가지로 차별화:
  1. 기존은 **같은 모델 + 다른 전처리**, 우리는 **다른 표현 + 다른 아키텍처**
  2. 기존은 탐지를 위해 **추가 forward pass 비용**을 지불, 우리는 캐스케이드가 이미 2차를
     돌리므로 **모드 A 에서 추가 비용 정확히 0** ⭐ ← M1 의 진짜 기여는 여기다
  3. 기존은 feature-space 적대적 예제, 우리는 **problem-space WAF 우회**

### 4.3 M4(다단 조기종료) — 우선순위 최하로 강등 권고

ACM SAC 2025 에 침입탐지용 early-exit 선행이 이미 있고, FastDet(암호화 트래픽 조기종료),
CSUR 서베이까지 있다. **구조는 완전히 기지 기법**이다.
M4 의 고유 논증은 *"게이트 최적화로 도달 불가능한 천장(7.29배)을 먼저 정량화하고 깬다"* 뿐인데,
이는 부수적이다.

→ **권고: M1 → M2 순으로 진행하고 M4 는 시간이 남을 때만.**
(✅ 2026-08-06 docs/11 §2 우선순위 표에 반영 완료. 교수 확인 후 확정.)

### 4.4 FE 지표 — **채택 확정 (2026-09-15)** + 원문 Eq.5 와 해석

Tasdemir 의 **F1 Efficiency** 는 정확도–지연을 하나의 스칼라로 묶는다.
**경쟁 논문의 지표로 우리 캐스케이드를 평가해 보이면** 대조가 가장 깔끔해진다.
우리는 τ 스윕이 있으므로 **α 를 바꿔가며 최적 τ 가 어떻게 이동하는지**까지 그릴 수 있다 —
저쪽은 고정 운영점이라 못 하는 것이다.

**→ 채택한다.** docs/13 §1.9 발견 ③ 이 "미결로 남겨 둘 수 없다"고 판정했고(최근접 선행이 실제로
쓰는 지표라 대조에 사실상 필수), 구현 비용은 `src/eval/metrics.py` 한 함수다.
**docs/11 §16.3 의 "FE 채택 여부 미결"은 이것으로 닫힌다.**

**원문 정의 (PDF `docs/reports/papers/2312.13041v1.pdf` §IV-A Eq.5 직접 확인, 2026-09-15)**

```
FE = α·F1 + (1−α)·l        where α ∈ [0,1],  l ∈ (0,1] is normalised inference time (ms)
```

**⚠️ 원문 표기에 모호함이 있다 — 우리가 내린 해석을 남긴다.**

문자 그대로 *"정규화 추론시간"* 을 읽으면 **느릴수록 FE 가 커진다.** 지표의 취지와 정반대다.
그런데 같은 논문 Fig.2 설명은 *"α 를 1.00 → 0.98 로 낮추면 추론이 느린 transformer 계열이
순위 하단으로 밀린다"* 고 적는다. 이 서술과 정합하는 해석은 하나뿐이다:

> **`l` 은 "빠를수록 1 에 가까운 속도 점수"다.** `l = (기준 지연) / (해당 방법의 지연)`.
> 정의역이 `[0,1]` 이 아니라 **`(0,1]` 로 0 을 배제**한 것도 나눗셈 형태를 시사한다
> (뺄셈 판본 `1 − t/t_max` 라면 0 이 정상적으로 나온다).

- 우리 구현은 이 해석을 따르고, 기준 지연은 **비교 대상 중 최소 지연**을 쓴다.
- ⚠️ **이 해석은 우리가 추론한 것이지 원문이 명시한 것이 아니다.** 논문에 FE 를 실을 때
  각주로 이 사실을 밝힌다 — 심사에서 "원문과 부호가 반대 아니냐"는 질문이 나올 수 있는 지점이고,
  조용히 넘어가면 우리가 정의를 바꾼 것처럼 보인다.
- α 기본값은 Tasdemir 의 주 시나리오인 **0.98** 을 쓴다(α=1.0 이면 FE 는 F1 로 퇴화한다 —
  구현의 방향 검증 테스트가 이 성질을 쓴다).

**⚠️ 대조할 때의 한계** — 저쪽 FE 수치와 **직접 비교하지 말 것.** `l` 이 상대값이라
FE 는 "그 비교군 안에서의 순위"만 의미가 있다. 비교군이 다르면(저쪽 35개 방법 vs 우리 모델들)
같은 모델도 FE 가 달라진다. 우리는 **우리 모델들끼리의 재랭킹**에만 쓴다.

---

## 5. 열린 결정

- [x] **FE(F1 Efficiency) 지표 채택 여부** → **채택 확정(2026-09-15, §4.4).** 원문 Eq.5 를 PDF 로
      확인하고 `l` 의 모호함에 대한 해석까지 §4.4 에 고정했다. 구현은 `src/eval/metrics.py` 한 곳.
- [ ] **M4 진행 여부** — §4.3 근거로 강등 권고. 교수님 확인 필요.
- [ ] **RQ4 서술 재조정** — Kutlimuratov 2026 이 흐름 기반 탐지를 이미 하고 있으므로,
      우리 기여를 "경계의 정량 증명(F12)"으로 좁힐 것. docs/06 §5.5 와 함께 갱신.
- [ ] **유료 논문 4편 확보**(§1.1) — M4 포기 시 3편 불필요.
- [ ] 서지정보 최종 확인(docs/11 G5) — 위 표의 DOI·권호는 PDF 1쪽에서 직접 읽은 값이나,
      Tasdemir 는 **arXiv 프리프린트**이므로 IEEE 게재 여부를 논문 제출 전 재확인할 것.

---

## 6. 요약 — 이 문서가 확정한 것

1. 비용 축 선행은 **존재한다**(Tasdemir 2023). 숨기지 말고 **먼저 인용하고 대조**한다.
2. 차별화는 **표현 이질성 · 불확실성 라우팅 · τ 연속 스펙트럼 · 회피 축** 네 가지로 유지된다(§2.3).
3. F7·M1 의 주장 강도를 **낮춘다**(§4.1, §4.2). 낮춘 뒤에도 기여는 남으며, F7 은 오히려
   problem-space 라는 점에서 더 강해진다.
4. **M4 는 후순위로 강등** 권고(§4.3).
5. RQ4 는 "흐름으로 이동" 이 아니라 **"경계의 정량 증명"** 으로 초점을 좁힌다(§3.1).
