# 데이터셋 품질 발견(라벨 오류·벤치마크 결함) 논문 — 심사 기준·흔한 반론·국내 학회지 맥락

> 조사일 2026-12-15. "Cited Findings" 는 직접 열어 본 페이지 또는 검색 결과에서 확인한 내용만 적었다. 확인하지 못한 것은 "Gaps" 에, 추론은 "Inferences" 에 따로 두었다.
> ⚠️ OpenReview(openreview.net, api.openreview.net)는 자동 접근을 막는 브라우저 확인 페이지(`/challenge`)를 띄워 **실제 리뷰 원문을 하나도 읽지 못했다.** 따라서 "흔한 반론" 절은 공식 심사 지침과 해당 분야 선행 논문 구조에서 추론한 것이며, 리뷰 원문 인용이 아니다.

## 1. 데이터셋·벤치마크 품질 논문의 평가 기준 (NeurIPS D&B / E&D, Datasheets, Paullada et al.)

### Takeaway
NeurIPS 2026 E&D 트랙(구 D&B 트랙)은 "기존 데이터셋·평가의 감사(Auditing)·결함 노출"을 정식 기여 유형으로 두고, "베이스라인을 이길 필요는 없다"고 명시한다. 대신 기준은 **"피상적 관찰이 아니라 엄밀하고 체계적인 분석"**, **독립적으로 검증 가능한 주장**, 그리고 데이터 문서화(오류·노이즈·정정판·구버전 지원)다.

### Cited Findings
- 2026년부터 트랙 이름이 Datasets & Benchmarks → **Evaluations & Datasets(E&D)** 로 바뀌었다 — [NeurIPS 2026 E&D Reviewing Guidelines](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- 기여 유형에 "Reproducibility, Auditing, and Stress-Testing of Evaluations", "Dataset Documentation, Auditing, and Responsible Data", "Data-Centric Methods and Empirical Analyses" 가 명시돼 있다. 즉 기존 데이터셋 감사 논문이 정식 범주다 — [같은 지침](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- 핵심 평가 축은 Quality·Clarity·Significance·Originality. Quality: "Is the submission technically sound, and are the claims well-supported by empirical, analytical, or conceptual arguments?" — [같은 지침](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- Originality: "Providing novel insights, exposing failure modes, evaluating existing methods, or framing new metrics is equally valuable." — 결함 노출 자체를 독창성으로 인정 — [같은 지침](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- 감사·스트레스 테스트 유형 기준: "Findings must be grounded in rigorous, systematic analysis — not superficial observations." 부정적 결과에 대해서는 "is it deep and carefully controlled?" 를 묻고, 부정적 결과는 "valuable when rigorously supported" — [같은 지침](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- 데이터 중심 실증 분석 유형: "Negative findings are valued when well-supported." 코드가 없으면 "Claims must be independently verifiable." — [같은 지침](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- 벤치마크 분석은 "benchmark saturation or overfitting is adequately addressed" 여부를 보고, 평가 방법론은 "New framing is sufficient - no need to beat a baseline." — [같은 지침](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- 모든 리뷰어는 저자의 평가 주장(무엇을 주장하는지, 어떤 가정 아래인지, 한계는 무엇인지)을 점검해야 한다. 분석형 논문은 코드 공개가 "권장"이고, 코드 미제출 사유를 평가한다. 데이터셋을 내놓는 논문은 Croissant 메타데이터 파일이 필수다 — [같은 지침](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- 2023 D&B 리뷰 양식 항목: 요약, 강점(의의·관련성·품질·명료성·윤리, 데이터셋은 접근성·책임성·투명성), 개선점, 한계, **정확성**(데이터셋이 "constructed in a sound way"인지, 실험 설계가 적절한지), 명료성, **선행 연구와의 관계**, **문서화**(수집·구성, 가용성·유지보수, 윤리적 사용), 윤리, 총점, 확신도. 단 2023 지침에는 기존 데이터셋을 비판·분석하는 논문에 대한 별도 지침이 **없다** — [NeurIPS 2023 D&B Review Guidelines](https://neurips.cc/Conferences/2023/DatasetsAndBenchmarks/ReviewGuidelines)
- NeurIPS 블로그(2025-03-10): 명확한 지침이 없으면 리뷰어 평가가 일관되지 않다는 문제 인식. 데이터는 Hugging Face·Kaggle·OpenML·Dataverse 등 장기 접근이 보장되는 저장소에 올려야 하고, Croissant 기계 판독 메타데이터가 필수다. 문서화 틀로 datasheets, data statements, data cards 등을 권장한다 — [NeurIPS Blog, Raising the Bar for Dataset Submissions](https://blog.neurips.cc/?p=1241)
- Datasheets for Datasets 의 7개 절: Motivation, Composition, Collection Process, Preprocessing/cleaning/labeling, Uses, Distribution, Maintenance — [Gebru et al., arXiv 1803.09010v8](https://arxiv.org/html/1803.09010v8)
- Datasheets 의 오류 관련 질문(원문): Composition 절 "Are there any errors, sources of noise, or redundancies in the dataset? If so, please provide a description." / Maintenance 절 "Will the dataset be updated (e.g., to correct labeling errors, add new instances, delete instances)?", "Is there an erratum? If so, please provide a link or other access point.", "Will older versions of the dataset continue to be supported/hosted/maintained?" — [Gebru et al.](https://arxiv.org/html/1803.09010v8)
- Paullada, Raji, Bender, Denton, Hanna, "Data and its (dis)contents: A survey of dataset development and use in machine learning research", *Patterns* 2(11), 100336 (2021). 데이터셋 수집·구성·공유 방식이 연구 문제와 방법을 좌우한다는 점, 지배적인 수집·사용 관행의 한계를 정리하고 "more cautious and thorough understanding of data" 를 촉구한다 — [arXiv 2012.05345](https://arxiv.org/abs/2012.05345) (Cell Press 본문 페이지는 403으로 막혀 본문 세부 인용은 확인하지 못함)

### Inferences
- 우리 SR-BH "경로 셸 명령 삽입 = CmdI 0행" 발견은 E&D 지침상 "Dataset Auditing" 또는 "Data-Centric Empirical Analyses" 에 해당한다. 통과 조건은 (a) 체계적 탐지 절차, (b) 독립 검증 가능성(코드·행 목록 공개), (c) 결론에 미치는 영향이 "deep and carefully controlled" 하게 측정되는 것이다.
- E17 결과("유지 확인 안 됨", p 0.30~0.66)는 지침상 "negative finding" 이다. 엄밀하게 통제됐다면(사전 고정 규칙, 같은 fold) 가치가 인정된다. 다만 `_rlp` 가 원 라벨과 fold 배정이 달라 짝 비교가 안 된다는 점은 "carefully controlled" 를 묻는 리뷰어에게 약점으로 지적될 수 있다.
- Datasheets 의 Maintenance 질문들(정정판·errata·구버전 지원)을 보면, "보정 라벨 목록 공개 + 원본/보정본 병행 유지"가 문서화 측면의 기대치다.

### Gaps
- Paullada et al. 본문 중 라벨 품질·주석 문제를 다루는 절의 원문 인용은 확보하지 못했다(cell.com 403, arXiv 초록 페이지에는 본문 없음).
- NeurIPS 2026 E&D 의 "Extended Reviewer Guidelines"(neurips.cc/Conferences/2026/EvaluationsDatasetsExtendedReviewerGuidelines)는 존재를 확인했지만 내용은 읽지 않았다.

## 2. 라벨 오류 논문에 반복되는 리뷰어 반론과 저자의 선제 대응

### Takeaway
OpenReview 리뷰 원문은 접근이 막혀 **직접 인용할 수 없었다.** 다만 같은 계열의 대표 논문(Northcutt et al. 2021, CICIDS2017 재검토 논문들)은 공통적으로 "알고리즘 탐지 + 사람 검증 → 오류율 정량화 → 결론(성능·순위) 변화 측정 → 정정판 공개" 구조를 쓴다. 이것이 "임의적이다 / 그래서 뭐가 달라지나 / 방법 기여가 없다"라는 반론에 대한 표준 선제 대응이다.

### Cited Findings
- Northcutt, Athalye, Mueller, "Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks", NeurIPS 2021 Datasets and Benchmarks 트랙. 흔히 쓰이는 10개 벤치마크 test set 의 라벨 오류를 추정했다(평균 3.3~3.4%). 예를 들어 ImageNet 검증셋에서 2,916건, 약 6%다. 방법은 confident learning 으로 후보를 알고리즘으로 찾고 사람이 검증하는 방식이다 — [arXiv 2103.14749](https://arxiv.org/abs/2103.14749), [ar5iv HTML](https://ar5iv.arxiv.org/html/2103.14749)
- Engelen, Rimmer, Joosen, "Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study"(IEEE SPW 2021, pp. 7–12). 트래픽 생성·flow 구성·특징 추출·라벨링 문제를 보고했고, 원 트래픽 trace 의 20% 이상을 재구성하거나 재라벨링했다. 정정본에서 ML 벤치마크가 유의하게 개선됐고, "data collection issues may have enormous impact on model evaluation" 이라고 적었다 — [KU Leuven Lirias PDF](https://lirias.kuleuven.be/retrieve/713070), [dblp](https://dblp.uni-trier.de/rec/conf/sp/EngelenRJ21.html)
- Lanvin et al., "Errors in the CICIDS2017 dataset and the significant differences in detection performances it makes"(CRiSIS 2022, Springer LNCS). 패킷 순서 뒤바뀜, 패킷 중복, "수행됐지만 올바르게 라벨되지 않은 공격"을 찾아냈고, 정정이 지도학습 침입탐지 평가에 미치는 영향을 측정했다 — [HAL](https://hal.archives-ouvertes.fr/hal-03775466), [Springer](https://link.springer.com/chapter/10.1007/978-3-031-31108-6_2)
- 후속 연구가 Engelen et al. 정정본을 기반으로 삼고, "Attempted" 라벨 flow 를 데이터셋 저자 권고에 따라 benign 으로 재라벨링해 사용한다. 정정본이 공개 자산이 되어 후속 인용을 낳은 사례다 — [arXiv 2611.00713](https://arxiv.org/pdf/2611.00713)
- 데이터셋 무결성 수준이 서로 다른 데이터셋들에서 ML 이상탐지 평가가 어떻게 달라지는지 다룬 사례 연구도 있다 — [arXiv 2401.16843](https://arxiv.org/pdf/2401.16843)
- E&D 지침은 감사 논문에 "not superficial observations", "independently verifiable" 를 요구한다(1절 인용). 아래 반론 목록은 이 문장들의 직접적인 함의다 — [NeurIPS 2026 E&D](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)

### Inferences (리뷰 원문 미확인 — 지침과 선행 논문 구조에서 추론)
흔한 반론과 그에 대응하는 선제 대응 패턴:

| 예상 반론 | 왜 나오나 | 선행 논문이 쓴 선제 대응 | 우리 논문(SR-BH) 적용 |
|---|---|---|---|
| "데이터셋 하나뿐" | 일반화 의문 | Northcutt 은 10개 데이터셋. CICIDS 논문들은 1개지만 "업계 표준 데이터셋"임을 근거로 의의를 주장 | SR-BH 1개 → 제목과 주장을 "SR-BH 사례 연구"로 한정하고, 다른 웹 공격 데이터셋(CSIC 등)에도 같은 패턴이 있는지 **간이 점검**이라도 하면 방어력이 커진다 |
| "재라벨링이 주관적이다 / 1인 판정" | 판정 신뢰도 | Northcutt: 사람 검증 단계를 둠. Engelen: 원시 데이터·도구 수작업 추적 | 우리 규칙은 **결정적 정규식 + 사전 고정**(학습 전 고정, 263fb82) → "주관 판정이 아니라 재현 가능한 규칙"으로 서술. 단 T8(2인 감사)은 생략했으므로 70.9% 수치는 "가능성" 수준으로만 쓴다 |
| "휴리스틱 정규식이라 오탐·누락이 있다" | 탐지 절차의 정밀도·재현율 | 표본 수작업 검증으로 정밀도 보고 | `relabel_eval.py --audit` 표본으로 **규칙 정밀도를 보고**하고, 놓친 변형(인코딩 등)은 한계로 명시 |
| "이미 알려진 문제" | 신규성 | 관련 연구 절에서 기존 지적과 차이를 명시 | SR-BH 라벨 문제를 지적한 선행 문헌이 있는지 확인 필요(미조사). 없다면 "처음 정량화"라고 쓰고, 있다면 "규모·영향 정량화"로 낮춘다 |
| "그래서 결론이 어떻게 바뀌나(so what)" | 영향 | Northcutt: 벤치마크 순위 불안정. Engelen/Lanvin: 탐지 성능 차이 | 우리에게 가장 강한 카드: 원 라벨 SQLi→CmdI 오답의 약 절반이 의미상 정답 → **DistilBERT 의 "공격 종류 구분 이득"이 보정 라벨에서 확인되지 않음**(E17). 즉 "라벨 특이점이 모델 비교 결론을 만들어낸다"는 메커니즘 |
| "방법론 기여가 없다" | 학회 기대 | E&D 는 "no need to beat a baseline" 명시. Engelen 은 정정 파이프라인 자체를 기여로 둠 | 감사 도구(`--relabel-path-cmdi`, 감사 스크립트)와 보정 라벨 목록을 공개 산출물로 내놓고, 권고(체크리스트)를 기여로 명시 |
| "통제 비교가 아니다" | E&D 의 "carefully controlled" | — | `_rlp` 는 fold 배정이 원 라벨 실행과 달라 짝 비교가 불가하다 → 이를 한계로 밝히거나 fold 를 고정한 재실행을 검토 |

### Gaps
- **OpenReview 리뷰 원문 미확보**: Northcutt et al.(forum id `XccDXrDNLek` 로 시도)을 비롯한 D&B 라벨 오류 논문의 실제 리뷰 코멘트, 점수, 메타리뷰를 읽지 못했다. 원인은 openreview.net 의 자동화 차단 challenge 다. 브라우저로 직접 열어 확인하는 것을 권한다. 위 반론 표는 실제 리뷰 인용이 **아니다.**
- Northcutt 초록에 있는 "정정 라벨에서 저용량 모델이 더 낫다(예: ResNet-18 > ResNet-50)"는 순위 역전 주장은 기억에 근거한 것이고 이번 조사에서 페이지로 확인하지 않았다. 인용하려면 arXiv 초록을 직접 확인해야 한다.
- Engelen 논문의 구체적인 벤치마크 수치는 PDF 를 열지 않아 확인하지 못했다.
- SR-BH 라벨 품질을 다룬 선행 문헌이 있는지는 이번 범위에서 조사하지 않았다(신규성 반론 대응에 필요).

## 3. 기여를 어떻게 구성하면 "발견 논문"으로 충분해지나

### Takeaway
확인된 선행 사례에서 공통으로 보이는 기여 묶음은 다섯 가지다: ① 체계적 탐지 절차, ② 규모 정량화, ③ 원인(메커니즘) 설명, ④ 평가 결론에 미치는 영향, ⑤ 정정판·권고 공개. E&D 지침도 "새 통찰·실패 양상 노출"을 독창성으로 인정하므로, ①~④가 엄밀하면 방법론 기여 없이도 기준에 들어간다.

### Cited Findings
- 탐지 절차 + 사람 검증 + 정량화: confident learning 으로 후보를 찾고 사람이 검증해 10개 데이터셋의 오류율을 보고 — [Northcutt et al.](https://arxiv.org/abs/2103.14749)
- 원인을 파이프라인 단계별로 설명: 트래픽 생성 → flow 구성 → 특징 추출 → 라벨링 각 단계의 문제를 보고 — [Engelen et al.](https://lirias.kuleuven.be/retrieve/713070)
- 영향 측정: 정정이 지도학습 탐지 성능을 유의하게 바꾼다는 점을 보고 — [Lanvin et al.](https://hal.archives-ouvertes.fr/hal-03775466), [Engelen et al.](https://lirias.kuleuven.be/retrieve/713070)
- 정정판 공개가 후속 연구의 기반이 된 사례 — [arXiv 2611.00713](https://arxiv.org/pdf/2611.00713)
- 결함 노출은 독창성으로 인정되고 베이스라인 경신은 필요하지 않다 — [NeurIPS 2026 E&D](https://neurips.cc/Conferences/2026/EvaluationsDatasetsReviewerGuidelines)
- 문서화 기대(오류·노이즈 기술, 정정 업데이트, errata, 구버전 유지) — [Datasheets](https://arxiv.org/html/1803.09010v8)

### Inferences
- 우리 논문에 맞춘 기여 문장 뼈대(제안):
  1. **발견**: SR-BH 2020 에서 URL **경로**의 셸 명령 삽입 요청이 CmdI 로 라벨된 행은 0건이고 SQLi 17,643행·Normal 8,711행에 들어가 있다(사전 고정 규칙으로 탐지).
  2. **메커니즘**: 이 특이점 때문에 원 라벨에서 "SQLi→CmdI 오답"으로 집계되는 예측의 약 절반이 의미상으로는 정답이다.
  3. **영향**: 원 라벨에서 관찰된 DistilBERT·캐스케이드의 공격 종류 구분 이득이 보정 라벨에서는 유지되는지 확인되지 않는다(E17). 보정 라벨에서는 char-CNN 이 0.996 이라 속도–정확도 교환 구간 자체가 좁아진다.
  4. **산출물**: 감사 규칙·스크립트·보정 라벨 목록 공개, 그리고 "웹 공격 데이터셋에서 클래스 간 오답을 해석하기 전에 라벨 규칙을 점검하라"는 권고.
- E17 이 부정적 결과라서 오히려 "발견 → 결론 반전 가능성" 서사에 들어맞는다. 다만 "개선"이나 "오탐 감소" 같은 표현은 쓰지 말고(CLAUDE.md 규칙), "확인 안 됨"이라고 쓴다.

### Gaps
- 국내외 학회가 "발견만 있는 논문"을 얼마나 받아들이는지 보여 주는 정량 통계(채택률 등)는 찾지 못했다.

## 4. 한국 학회지 맥락 — 정보보호학회논문지(JKIISC)

### Takeaway
정보보호학회논문지는 격월간 KCI 등재지이고 범위는 암호학부터 정책까지 넓다. 확인된 침입탐지 관련 게재 사례는 **데이터셋 "구축"**(ROS IDS 데이터셋, 11쪽)과 **전처리 비교 연구** 위주였다. **기존 데이터셋의 라벨 오류나 품질을 분석한 JKIISC 논문은 이번 검색에서 찾지 못했다.** 투고 규정(분량·기여 문장 요건) 원문도 확보하지 못했다.

### Cited Findings
- 정보보호학회논문지: 격월간, pISSN 1598-3986 / eISSN 2288-2715. 발간 목적은 "정보보호 분야(암호학, 정보통신공학, 전산학, 수학, 법/제도, 정책 분야)의 발전 및 학술적 연구 기반 조성" — [KoreaScience JBBHCB](https://koreascience.kr/journal/JBBHCB.page)
- 게재 사례(데이터셋 구축형): 김형훈·이승민·허재웅·조효진, 「ROS 침입 탐지 시스템을 위한 공격 데이터셋 구축」, 34권 4호, pp. 681–691(**11쪽**), 2024. 2024.06.07 접수 → 07.23 심사 → 08.31 게재(약 3개월). DOI 10.13089/JKIISC.2024.34.4.681 — [KoreaScience](https://koreascience.kr/article/JAKO202425043225210.pub?lang=ko)
  - 구성: I. 서론 / II. 배경지식(ROS 구성요소·통신 구조) / III. 관련 연구(ROSIDS23) / IV. 공격 시나리오 및 데이터셋(4.1 시나리오, 4.2 생성·수집 환경, **4.3 데이터셋 라벨링**, 4.4 구성) / V. 결론. 별도 "모델 성능 실험" 절은 목차에 보이지 않는다.
  - 기여 서술 방식: 기존 데이터셋(ROSIDS23, 4개 시나리오)과 비교해 **무엇이 추가됐는지**(시나리오 3개 추가, 총 8개, pcap+CSV 공개)를 구체적으로 대비했다.
  - 라벨링 규칙을 본문에 명시했다(공격 실행 전후 포트를 비교해, 새로 생긴 포트로 간 패킷을 공격으로 표시) — [같은 페이지(검색 요약)](https://koreascience.kr/article/JAKO202425043225210.pub?lang=ko)
- 같은 학회지에 NGIDS-DS 공개 데이터셋으로 GRU 침입탐지의 전처리 기법을 비교한 연구도 실렸다(검색 요약으로 확인, 서지 세부는 미확인) — [KoreaScience 권호 목록 v32n4](https://www.koreascience.kr/journal/JBBHCB/v32n4.page?lang=ko), [v32n2](https://koreascience.kr/journal/JBBHCB/v32n2.page?lang=ko)
- 한국정보보호학회 하계학술대회 우수 논문은 정보보호학회논문지 게재 추천 대상이다 — [보안뉴스](https://m.boannews.com/html/detail.html?idx=130053)
- (국외 비교) 데이터셋 결함 분석은 보안 분야에서 워크숍(IEEE SPW)과 학회(CRiSIS) 논문으로 게재된 선례가 있다 — [dblp Engelen SPW 2021](https://dblp.uni-trier.de/rec/conf/sp/EngelenRJ21.html), [Springer CRiSIS](https://link.springer.com/chapter/10.1007/978-3-031-31108-6_2). Engelen 은 6쪽 분량(pp. 7–12)이다.

### Inferences
- JKIISC 에는 데이터셋 "구축" 논문이 실린다. 따라서 "기존 데이터셋 감사 + 보정 라벨 공개"는 구축 논문과 비슷한 틀(배경 → 관련 연구 → **라벨 규칙 명시** → 데이터 구성/통계 → 결론)로 무리 없이 들어갈 것으로 보인다. 다만 순수 품질 분석 선례를 찾지 못했으므로, 심사위원이 "탐지 성능 기여"를 기대할 위험이 있다. 우리 논문은 캐스케이드 속도–정확도 실험을 본체로 두고 라벨 특이점을 **두 번째 기여**로 묶는 편이 이 학회지 관행에 더 맞을 가능성이 높다.
- ROS 논문 사례로 보면 분량은 약 10~12쪽 수준이 하나의 기준점이다(표본 1편이라 일반화 불가).
- 기여 서술은 "기존 대비 무엇이 다른가"를 수치와 목록으로 대비하는 방식이 관찰됐다. 우리는 "원 라벨 vs 보정 라벨" 대비표(행 수, 클래스별 이동, 지표 변화)가 그 역할을 할 수 있다.

### Gaps
- **투고 규정 원문**(분량 상한, 초록·키워드 형식, 기여 문장 요구 여부, 심사 기준표)을 kiisc.or.kr 에서 찾지 못했다. 검색 결과는 다른 학회(한국컴퓨터정보학회 등) 규정만 잡혔다 → 학회 홈페이지나 투고 시스템에서 직접 확인해야 한다.
- KCI·DBpia 에서 "CICIDS2017 재라벨링", "레이블 노이즈 침입탐지", "데이터셋 품질" 키워드로 한 JKIISC 논문은 검색 엔진으로 찾지 못했다. 검색 엔진 색인의 한계일 수 있으므로 KCI 사이트 직접 검색이 필요하다. **"국내 학회지에 선례가 없다"고 단정하지 말 것.**
- JKIISC 의 평균 분량과 심사 기간은 1편(11쪽, 약 3개월)만 확인했다.
