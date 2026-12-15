# 라벨 오류·주석 인공물·벤치마크 결함을 주 기여로 삼은 ML 논문의 구조와 논증 방식

> 조사일 2026-12-15. 각 논문은 ar5iv/arXiv 본문 또는 초록을 실제로 읽고 정리했다.
> **표기 규칙** — "검증": 이번 조사에서 본문·초록에서 직접 확인한 내용. "추론": 확인한 내용으로부터 내가 끌어낸 해석.
> 학회명 가운데 본문 페이지에서 직접 확인하지 못한 것은 "(학회명 미확인 — 기억)"으로 따로 표시했다.

대상 논문 (8편):
1. Northcutt, Athalye, Mueller — *Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks*, NeurIPS 2021 Datasets & Benchmarks — https://arxiv.org/abs/2103.14749
2. Northcutt, Jiang, Chuang — *Confident Learning: Estimating Uncertainty in Dataset Labels* (JAIR 2021 — 학회명 미확인, 기억) — https://arxiv.org/abs/1911.00068
3. Gururangan et al. — *Annotation Artifacts in Natural Language Inference Data* (NAACL 2018 — 미확인, 기억) — https://arxiv.org/abs/1803.02324
4. McCoy, Pavlick, Linzen — *Right for the Wrong Reasons: Diagnosing Syntactic Heuristics in NLI* (HANS) (ACL 2019 — 미확인, 기억) — https://arxiv.org/abs/1902.01007
5. Geirhos et al. — *Shortcut Learning in Deep Neural Networks* (Nature Machine Intelligence 2020 — 미확인, 기억) — https://arxiv.org/abs/2004.07780
6. Beyer et al. — *Are we done with ImageNet?* (arXiv 2020) — https://arxiv.org/abs/2006.07159
7. Recht, Roelofs, Schmidt, Shankar — *Do ImageNet Classifiers Generalize to ImageNet?* (ICML 2019 — 미확인, 기억) — https://arxiv.org/abs/1902.10811
8. 체계적 노이즈(인스턴스 의존 노이즈) 관련: Chen et al., *Beyond Class-Conditional Assumption: A Primary Attempt to Combat Instance-Dependent Label Noise*, AAAI-21 (검증: AAAI 35(13) 11442–11450) — https://ojs.aaai.org/index.php/AAAI/article/view/17363 / https://arxiv.org/abs/2012.05458. 보조로 Wei et al. CIFAR-N (ICLR 2022, 검증) — https://arxiv.org/abs/2110.12088, Algan & Ulusoy (arXiv 2020) — https://arxiv.org/abs/2003.10471

---

## Q1. 어떤 기여 프레이밍을 썼는가 (발견 / 정량화 / 순위 영향 / 보정본 공개 / 도구·방법)

### Takeaway
"버그 리포트"로 그치지 않은 논문들은 공통적으로 기여를 **발견 → 원인·패턴 → 정량화 → 평가 결론에 미치는 영향 → 공개 자원(보정본·어려운 부분집합·코드) → 권고**의 4~5개 항목으로 나눠 적었다. 특히 "평가 결론(순위·진척도)이 달라진다"를 별도 기여 항목으로 세운 점이 핵심이다.

### Cited Findings
**Northcutt et al. 2021 (Pervasive Label Errors)** — 본문의 기여 4개(검증):
- (1) 발견: 표준 벤치마크 10개의 **테스트셋**에서 라벨 오류를 찾음 — [arXiv 2103.14749](https://ar5iv.labs.arxiv.org/html/2103.14749)
- (2) 공개 자원: 스크립트와 보정한 테스트셋 공개, 다수 오류를 사람이 고침 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)
- (3) 용량 분석: 큰 모델이 오라벨 부분집합에서 **원 라벨** 기준으로는 더 잘하지만 **보정 라벨** 기준으로는 더 못함 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)
- (4) 모델 선택 위험: 테스트 라벨 오류 비율이 조금만 늘어도 표준 정확도가 잘못된 모델을 고르게 됨 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)

**Northcutt et al. (Confident Learning)** — 방법·이론 프레이밍(검증):
- CL 이 라벨 오류를 정확히 찾고 결합 분포를 정확히 추정하는 "현실적 충분조건"을 증명했다고 주장, CIFAR 에서 경쟁 방법 7개보다 우수 — [arXiv 1911.00068](https://ar5iv.labs.arxiv.org/html/1911.00068)
- 즉 이 논문은 "데이터 결함 발견" 논문이 아니라 **탐지 도구** 논문이고, ImageNet 의 온톨로지 문제(예: *projectile* 로 라벨된 645장이 *missile* 로 보임, *maillot* 중복 클래스)를 부수 발견으로 보고 — [같은 논문](https://ar5iv.labs.arxiv.org/html/1911.00068)

**Gururangan et al. 2018 (Annotation Artifacts)** (검증):
- 핵심 주장: 가설 문장만 보는 fastText 분류기가 SNLI 의 약 67%, MultiNLI 의 약 53%(matched 52.3%, mismatched 53.9%)를 맞힘(다수 클래스 기준선 약 34~35%) → "NLI 모델의 성공은 지금까지 과대평가되었다" — [arXiv 1803.02324](https://ar5iv.labs.arxiv.org/html/1803.02324)
- 공개 자원: SNLI·MultiNLI 의 Hard 테스트 부분집합 공개, 원 벤치마크와 함께 쓰도록 권장 — [같은 논문](https://ar5iv.labs.arxiv.org/html/1803.02324)

**McCoy et al. 2019 (HANS)** — 기여 3개(검증):
- HANS 진단 평가셋 제안 / 그것으로 MNLI 학습 SOTA 모델의 결함 노출 / HANS 류 예제로 학습 데이터를 보강하면 결함이 줄어듦을 보임 — [arXiv 1902.01007](https://ar5iv.labs.arxiv.org/html/1902.01007)

**Beyer et al. 2020 (Are we done with ImageNet?)** — 기여 4개(검증):
- 더 견고한 사람 주석 절차로 ImageNet 검증셋 재라벨(ReaL) / ReaL 로 최신 분류기 재평가 → 원 라벨이 보여주는 것보다 진척이 작음 / 라벨링 편향에 대한 과적합 분석 / 학습 개선 2가지(시그모이드 손실, 정제된 학습셋) — [arXiv 2006.07159](https://ar5iv.labs.arxiv.org/html/2006.07159)

**Recht et al. 2019** — 기여 bullet 은 본문에 없음(검증). 내용상: 원 생성 절차를 재현한 새 테스트셋 2개(CIFAR-10.1, ImageNetV2) 공개, 원/새 테스트셋 비교 평가, 정확도 차이를 적응성·분포·일반화 성분으로 분해, 원-새 정확도의 선형 관계를 설명하는 데이터 모델 — [arXiv 1902.10811](https://ar5iv.labs.arxiv.org/html/1902.10811)

**Geirhos et al. 2020 (Shortcut Learning)** — 관점(perspective) 논문(검증):
- 지름길(shortcut) = "표준 벤치마크에서는 잘 되지만 더 어려운 조건으로 옮겨가지 못하는 결정 규칙". 여러 딥러닝 실패를 "같은 근본 문제의 다른 증상"으로 묶는 통합 프레임 제시 — [arXiv 2004.07780](https://ar5iv.labs.arxiv.org/html/2004.07780)

**Chen et al. AAAI-21 (IDN)** (검증):
- 가설 검정으로 "실세계 데이터(Clothing1M)의 노이즈는 클래스 조건부(CCN)일 가능성이 낮다"를 보이고, 인스턴스 의존 라벨 보정 방법 SEAL 제안 — [arXiv 2012.05458](https://ar5iv.labs.arxiv.org/html/2012.05458), [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/17363)

### Inferences
- 기여 프레이밍은 대체로 세 유형으로 나뉜다. (가) **감사형**(Northcutt 2021, Beyer 2020, Recht 2019): 기존 테스트셋을 다시 보고 "결론이 바뀐다"를 보임. (나) **진단형**(Gururangan 2018, McCoy 2019): 데이터의 특정 패턴(인공물·휴리스틱)을 지목하고, 그 패턴이 없는 평가 부분집합을 만들어 성능 급락을 보임. (다) **도구·이론형**(Confident Learning, Chen 2021): 탐지·보정 방법을 내고 발견은 부수 결과로 둠.
- 어느 유형이든 "발견" 하나만으로 기여를 끝낸 논문은 없다. 최소한 **"그래서 무엇이 달라지는가"**(순위, 진척도, 과대평가 정도)가 독립 기여 항목으로 들어간다.

### Gaps
- 리뷰 기록(OpenReview 등)은 읽지 않았다. 따라서 "리뷰어가 무엇 때문에 받아들였는지"는 논문 본문에서 강조한 내용을 근거로 한 추론이다.
- Confident Learning·Gururangan·McCoy·Geirhos·Recht 의 학회명은 이번에 가져온 페이지에서 직접 확인하지 못했다(기억 기반).

---

## Q2. 논문 구조와 서사 순서

### Takeaway
감사형 논문의 표준 서사는 **"문제 정의 → 탐지 절차 → 사람 검증 → 정량화(데이터셋별 비율) → 평가 결론에 미치는 영향(순위 역전·진척 축소) → 남은 오류·실패 모드 분석 → 공개·권고"**다. 진단형 논문은 "가설(휴리스틱) → 평가셋 구성 → 성능 급락 → 원인이 데이터인지 모델인지 논의 → 완화 실험" 순서다.

### Cited Findings
- **Northcutt 2021 절 순서**(검증): 1 서론 → 2 배경·관련 연구 → 3 벤치마크 라벨 오류 식별 → 4 Mechanical Turk 로 라벨 오류 검증(4.1 Confident Learning 의 실패 모드) → 5 테스트 라벨 오류의 함의(5.1 보정 가능 집합에서의 벤치마킹, 5.2 벤치마크 불안정성) → 6 CL 이 표시한/표시하지 않은 ImageNet 오류에 대한 전문가 검토 → 7 논의, 부록 A~G(데이터셋, MTurk 상세, CL 상세, 재현성, 추가 결과, 실패 모드, 전문가 검토 상세) — [arXiv 2103.14749](https://ar5iv.labs.arxiv.org/html/2103.14749)
- **Beyer 2020 절 순서**(검증): 1 서론 → 2 ImageNet 라벨에 무엇이 잘못됐나(한 장에 여러 물체, 제한적 후보, 임의적 클래스 구분) → 3 검증셋 재라벨(후보 생성, 사람 평가, 라벨 집계와 지표) → 4 SOTA 재평가 → 5 남은 오류 분석 → 6 ImageNet 학습 개선 → 7 결론 — [arXiv 2006.07159](https://ar5iv.labs.arxiv.org/html/2006.07159)
- **Recht 2019 절 순서**(검증): 1 서론 → 2 정확도 하락의 잠재 원인(두 메커니즘 구별) → 3 실험 요약(데이터셋, 생성 방법, 결과, 후속 가설) → 4 데이터 정제가 ImageNet 에 미치는 영향 → 5 논의(적응성 격차, 분포 격차, 선형 적합 모델) → 6 관련 연구 → 7 결론 — [arXiv 1902.10811](https://ar5iv.labs.arxiv.org/html/1902.10811)
- **Gururangan 2018 절 순서**(검증): 1 서론 → 2 주석 인공물은 흔하다 → 3 인공물의 특성(3.1 어휘 선택, 3.2 문장 길이) → 4 NLI 모델 재평가 → 5 논의 — [arXiv 1803.02324](https://ar5iv.labs.arxiv.org/html/1803.02324)
- **McCoy 2019 절 순서**(검증): 1 서론 → 2 통사 휴리스틱 → 3 데이터셋 구성(3.1 통제) → 4 실험 설정 → 5 결과 → 6 논의(휴리스틱 독립성, 아키텍처 vs 학습 데이터, 데이터셋 난이도) → 7 HANS 류 예제로 학습 데이터 보강 → 8 관련 연구 → 9 결론 — [arXiv 1902.01007](https://ar5iv.labs.arxiv.org/html/1902.01007)
- **Confident Learning 절 순서**(검증): 1 서론 → 2 프레임워크와 문제 설정(가정·표기·목표) → 3 방법(3.1 Count: confident joint, 결합 분포 추정 / 3.2 Rank and Prune: 정제 방법 5종) → 4 이론(정리 1·2, 따름정리 1.1) → 5 실험(CIFAR-10, ImageNet, Amazon Reviews) → 6 관련 연구 → 7 결론 — [arXiv 1911.00068](https://ar5iv.labs.arxiv.org/html/1911.00068)
- **Geirhos 2020 절 순서**(검증): 생물 시스템의 지름길 학습 → 결정 규칙의 분류 → 기원(데이터셋의 지름길 기회, 판별 특징 조합) → 분야별 사례 → 진단(결과 해석, o.o.d. 검사, 귀납 편향) → 관련 연구 방향·결론 — [arXiv 2004.07780](https://ar5iv.labs.arxiv.org/html/2004.07780)

### Inferences
- 공통 골격: **"무엇이 잘못됐나(원인 유형 분류)"가 정량 결과보다 앞에 온다**(Beyer §2, Gururangan §2–3, McCoy §2). 독자가 오류의 "종류"를 먼저 이해해야 이후 숫자가 의미를 가진다는 설계로 보인다.
- **"탐지기 자신의 실패 모드" 절을 따로 둔다**(Northcutt §4.1·부록 F, Beyer §5 남은 오류). 이 절이 "우리 도구가 놓친 것"을 스스로 밝혀 신뢰도를 올린다.
- **완화·개선 실험으로 끝맺는다**(Beyer §6 학습 개선, McCoy §7 데이터 보강). "문제 지적 → 해법 시연"으로 닫으면 버그 리포트 인상이 줄어든다.

### Gaps
- Gururangan 2018 의 관련 연구 절 유무는 가져온 텍스트에서 확인되지 않았다(본문 5개 절만 확인).

---

## Q3. "단순 버그 리포트"가 아니라 실질적 기여임을 보인 실험

### Takeaway
가장 설득력 있는 장치는 **(1) 순위 역전·진척 축소**(평가 결론이 바뀐다), **(2) 오류가 체계적이라는 증거**(무작위가 아니라 특정 규칙·패턴에서 나옴), **(3) 문제 부분집합에서의 성능 급락**, **(4) 보정본·평가셋 공개**, **(5) 개선 실험**이다. 오류 비율 자체(예: 평균 3.3%)는 출발점일 뿐이고, 논문의 무게는 (1)(2)(3)에 실렸다.

### Cited Findings
**순위 역전 (Northcutt 2021, 검증)**
- ImageNet: "원래 오라벨된 테스트 예제의 비율이 단 6%만 늘어도 ResNet-18 이 ResNet-50 을 앞선다." CIFAR-10: "단 5%만 늘어도 VGG-11 이 VGG-19 를 앞선다." — [arXiv 2103.14749](https://ar5iv.labs.arxiv.org/html/2103.14749)
- 보정 가능 집합(correctable set) 기준 ImageNet top-1 순위: NASNet-large 1/34 → 29/34, Xception 2/34 → 24/34, ResNet-18 34/34 → 1/34 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)
- 정직하게 밝힌 반례: **전체 테스트셋** 순위는 라벨 보정 후에도 대체로 그대로였다(Recht 등 선행 연구와 일치) — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)
- 오류율(검증): MNIST 0.15%, CIFAR-10 0.54%, CIFAR-100 5.85%, Caltech-256 1.54%, ImageNet val 5.83%(2,916건 검증), QuickDraw 10.12%, 20news 1.09%, IMDB 2.90%, Amazon Reviews 3.90%, AudioSet 1.35%; 평균 "최소 3.3%". 전문가 검토로 CL 이 표시하지 않은 예제까지 포함하면 ImageNet 은 20% 가까이로 추정 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)

**진척 축소·라벨 편향 과적합 (Beyer 2020, 검증)**
- 원 ImageNet 정확도 → ReaL 정확도 회귀 기울기가 초기 모델 0.86 에서 최근 모델 0.51 로 떨어짐(p < 0.001) → 최근 진척의 일부는 실제 개선이 아님 — [arXiv 2006.07159](https://ar5iv.labs.arxiv.org/html/2006.07159)
- 라벨 편향 과적합: 라벨 동시 출현이 있는 클래스에서 최신 모델이 "편향 없는 오라클"을 넘음. 예: "desktop computer" 71.1% vs 오라클 상한 약 30% → 모델이 원 라벨링 절차의 **체계적 버릇**을 학습했다는 증거 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2006.07159)
- 개선 실험: 시그모이드 손실 + 정제된 학습셋(BiT-L 교차 fold 예측으로 불일치 라벨 제거, 약 90% 유지) → ResNet-50 900 epoch 에서 ImageNet top-1 78.5%(+2.5pt), ReaL +1.6pt(기준선은 ReaL 이 −0.9pt) — [같은 논문](https://ar5iv.labs.arxiv.org/html/2006.07159)

**문제 부분집합에서의 성능 급락 (Gururangan 2018, McCoy 2019, 검증)**
- Hard 부분집합(가설만 보는 분류기가 틀린 예제) 정확도는 전체 대비 12~16pt 낮음: DAM SNLI 84.7 → 69.4, ESIM 85.8 → 71.3, DIIN 86.5 → 72.7; MNLI matched DIIN 77.0 → 64.1 — [arXiv 1803.02324](https://ar5iv.labs.arxiv.org/html/1803.02324)
- 인공물의 구체 패턴: PMI 분석으로 모순(contradiction) 클래스에 부정어(nobody, no, never, nothing), 중립 클래스에 수식어·최상급·목적절(because), 함의 클래스에 일반어(animal, outdoors)·근사 수량어; 길이 — 중립 가설이 더 김(중앙값 9 토큰), 함의 가설의 60% 가 7 토큰 이하, SNLI 함의 가설의 8.8% 가 전제에 완전히 포함(중립·모순은 0.2%) — [같은 논문](https://ar5iv.labs.arxiv.org/html/1803.02324)
- HANS: 네 모델(DA, ESIM, SPINN, BERT) 모두 MNLI 에서는 약 67~84% 이지만 HANS 비함의(non-entailment) 예제에서는 거의 0%(대부분 10% 미만), BERT 는 주어-목적어 교환에서 0%. 사람은 MTurk 부분집합 평균 76%, 전문가 97% — [arXiv 1902.01007](https://ar5iv.labs.arxiv.org/html/1902.01007)
- 보강 실험: MNLI 에 HANS 류 예제 약 3만 개(MNLI 의 약 8%)를 넣으면 HANS 성능 회복, MNLI 정확도 영향은 엇갈림(BERT·ESIM 소폭 상승, DA·SPINN 하락) — [같은 논문](https://ar5iv.labs.arxiv.org/html/1902.01007)

**대안 가설 배제 (Recht 2019, 검증)**
- 정확도 하락: CIFAR-10 3~15%, ImageNet 11~14%. 순위는 대체로 보존(기울기 CIFAR-10 1.7, ImageNet 1.1). 통계 오차(신뢰구간이 너무 작음), 하이퍼파라미터 재조정, 새 테스트셋 일부로 학습, 교차검증 등을 검사해 "어느 것도 하락 크기를 설명 못함" → 적응적 과적합이 아니라 **분포 격차**가 주원인이라고 결론 — [arXiv 1902.10811](https://ar5iv.labs.arxiv.org/html/1902.10811)
- 데이터 정제 절차 자체의 영향: ImageNet 샘플링 전략 3가지 사이 top-1 이 약 14% 차이(TopImages 원본보다 약 2% 높음, MatchedFrequency 약 12% 낮음) → "라벨링·선별 절차가 곧 측정값을 바꾼다" — [같은 논문](https://ar5iv.labs.arxiv.org/html/1902.10811)

**원인(메커니즘) 설명**
- Gururangan: 크라우드 작업자가 빠른 휴리스틱(전제에서 단어 삭제, 목적절 추가, 부정어 삽입)을 썼고, SNLI 가이드라인 예시가 이 전략을 유도한 것으로 보인다고 설명 — [arXiv 1803.02324](https://ar5iv.labs.arxiv.org/html/1803.02324)
- McCoy: 실패 원인이 아키텍처인지 학습 데이터인지 논의하고 **학습 데이터 쪽**에 무게(같은 데이터로 학습한 SPINN 이 일부 사례에서 더 나음, 보강 데이터로 크게 개선 등) — [arXiv 1902.01007](https://ar5iv.labs.arxiv.org/html/1902.01007)
- Geirhos: 데이터셋에는 편향·주석 인공물 같은 "지름길 기회"가 있고, 데이터가 커져도 사라지지 않으며, DNN 은 가장 쉬운 해를 학습한다("최소 노력 원리"). i.i.d. 테스트셋은 의도한 해와 지름길 해를 구별할 수 없다 — [arXiv 2004.07780](https://ar5iv.labs.arxiv.org/html/2004.07780)
- Geirhos 의 진단 권고: o.o.d. 일반화 검사, 신중한 결과 해석, "머신러닝판 모건의 공준 — 지름길 학습으로 충분히 설명되는 것을 고차 능력 덕으로 돌리지 말라", 의도하지 않은 특징을 쓰는 강한 기준선 검사 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2004.07780)

### Inferences
- **"오류율"보다 "결론 변화"가 무게중심이다.** Northcutt 는 전체 테스트셋 순위가 거의 안 바뀐다는 불리한 사실을 인정하면서도, 보정 가능 부분집합·노이즈 비율 가상 증가 시나리오로 "불안정성"을 보이는 방식으로 기여를 지켰다. 즉 전체 지표 변화가 작아도 **영향이 집중되는 부분집합**을 정의하면 실질 기여를 보일 수 있다.
- **체계성(패턴)의 증거**가 "우연한 실수"와 "연구 대상"을 가른다: Gururangan 의 PMI 단어 목록, Beyer 의 오라클 상한 초과, McCoy 의 휴리스틱 계층. 오류가 **규칙으로 서술 가능**하면 원인 분석·완화 실험으로 이어갈 수 있다.
- **"가설만 보는 분류기"(Gururangan) 같은 강한 단순 기준선**은 데이터 결함을 정량화하는 값싼 도구로 반복해서 쓰인다(Geirhos 도 같은 권고).

### Gaps
- 순위 역전이 없었던(결론이 그대로였던) 라벨 감사 논문이 어떻게 받아들여졌는지에 대한 사례는 이번 조사에서 찾지 못했다.
- Northcutt 순위 표에서 "ResNet-50 20/24 → 2/24" 는 다른 표 값(분모 24)과 섞여 추출됐을 수 있어 본문 표에서 재확인 필요.

---

## Q4. 보정(교정) 결과 자체가 맞는지 어떻게 검증했는가

### Takeaway
표준은 **"자동 후보 추출로 검토량을 줄이고 → 다수 크라우드 작업자 + 명시적 합의 규칙 → 소규모 전문가 골드 표준/전문가 재검토"**의 3단계다. 모든 논문이 "보정 라벨도 완벽하지 않다"를 명시했다.

### Cited Findings
**Northcutt 2021 (검증)**
- 탐지: CL 로 관측 라벨–참 라벨 결합 분포를 추정하고 정규화 마진 기준 상위 ρ·n 개를 표시(ρ 는 추정 오류 비율). 표본 외(out-of-sample) 예측 확률 사용. 사람 검토 대상을 최대 90% 줄임 — [arXiv 2103.14749](https://ar5iv.labs.arxiv.org/html/2103.14749)
- 검증: 표시된 항목마다 **작업자 5명**, 5명 중 **3명 미만**이 주어진 라벨이 맞다고 하면 오류로 확정. 범주: correctable(다수가 CL 예측 라벨 선택) / multi-label(둘 다 선택) / neither(둘 다 아님) / non-agreement(다수 없음). QuickDraw·Amazon Reviews 는 무작위 표본만, 나머지는 표시된 항목 전수. 시급 $7.20(이미지당 5초 가정), 총비용 $1,623.29 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)
- 전문가 재검토(§6): CL 이 표시한 것과 **표시하지 않은 것** 모두 검토 → CL 표시 ImageNet 이미지는 오라벨일 가능성이 2.6배. 전문가는 저자 3명 + 숙련 라벨러 1명. MTurk 작업자가 예측 라벨을 골랐지만 전문가는 둘 다 틀렸다고 본 사례가 있음 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)

**Beyer 2020 (검증)**
- 후보: 모델 19개 중 6개 부분집합(재현율 97.1%, 정밀도 28.3%)으로 이미지당 후보 약 13 → 7.4개 — [arXiv 2006.07159](https://ar5iv.labs.arxiv.org/html/2006.07159)
- 골드 표준: 컴퓨터 비전 전문가 5명이 256장 라벨링. 모든 모델이 원 라벨에 동의한 이미지는 그대로 둬 검토 대상 50,000 → 24,889장 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2006.07159)
- 평가: 과제당 크라우드 평가자 5명(yes/no/maybe, yes·no 는 95% 확신 요구). 집계는 Dawid-Skene(평가자별 오류율 추정), 동물 이미지는 원 라벨을 가상의 6번째 평가자로 추가. 단순 다수결은 정밀도 90.8%·재현율 71.8% 로 열등하다고 판단 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2006.07159)
- 결과: 46,837장에 라벨 57,553개, 라벨 없는 3,163장은 버림. 재주석 이미지의 약 29% 가 여러 물체 또는 동의어 클래스 포함. 라벨과 평가자 응답 공개(github.com/google-research/reassessed-imagenet) — [같은 논문](https://ar5iv.labs.arxiv.org/html/2006.07159)

**Recht 2019 (검증)**
- 원 절차를 최대한 복제(같은 출처 Tiny Images·Flickr, 하위 클래스 분포 맞춤). CIFAR-10.1 은 저자 1명이 원 학생 주석자 역할, 다른 저자가 연구자 역할로 검토, 근접 중복 제거 및 최근접 이웃 10개 수작업 검토. ImageNetV2 는 원 과제 형식의 MTurk, 이미지당 작업자 10명 이상, 원 검증 이미지를 품질 통제용으로 섞음, 최종 데이터셋을 저자가 수작업 검토. MatchedFrequency 의 평균 선택 빈도 0.73 vs 원 검증셋 0.71 — [arXiv 1902.10811](https://ar5iv.labs.arxiv.org/html/1902.10811)

**McCoy 2019 (검증)**
- HANS 는 템플릿으로 생성(휴리스틱별 함의·비함의 템플릿 각 5개 × 1,000 예제 = 휴리스틱당 1만, 총 3만). 모든 예제를 검증했다고 주장하지 않고, 사람 판정은 부분집합에서만 수집(MTurk 평균 76%, 전문가 97%, 오류가 라벨 간 균형) — [arXiv 1902.01007](https://ar5iv.labs.arxiv.org/html/1902.01007)

**Confident Learning (검증)**
- ImageNet: 표시된 오류 500건 표본을 사람이 검토해 58% 가 다중 라벨·온톨로지 문제·실제 오류. 저자 스스로 "소규모" 검증이라고 함. Amazon Reviews 는 상위 20건을 정성적으로만 검토 — [arXiv 1911.00068](https://ar5iv.labs.arxiv.org/html/1911.00068)

**CIFAR-N (Wei et al., ICLR 2022, 검증)**
- CIFAR-10/100 학습셋을 Amazon Mechanical Turk 사람 주석으로 재라벨한 CIFAR-10N·100N 공개 — [arXiv 2110.12088](https://arxiv.org/abs/2110.12088)

### Inferences
- 공통 원칙: **보정 라벨을 만든 주체(모델)와 판정 주체(사람)를 분리**한다. 모델은 검토량을 줄이는 데만 쓰고, 최종 판정은 합의 규칙이 명시된 다수 평가자에게 맡긴다.
- **"표시되지 않은 것"을 표본 검토**해 탐지기의 재현율(놓친 오류)을 추정하는 단계(Northcutt §6)가 "보정 결과도 편향됐을 수 있다"는 반론을 미리 막는다.
- 평가자 간 일치도를 κ 같은 지표로 보고한 논문은 이번 표본에 없었다. 대신 **합의 임계값**(5명 중 3명), **집계 모델**(Dawid-Skene), **전문가 골드 표준 대비 정밀도·재현율**로 신뢰도를 보고했다.
- 1인(또는 LLM 1인) 판정만으로 보정한 논문은 이번 표본에 없다. 최소 기준선은 "다수 평가자 + 명시 규칙" 또는 "규칙 기반 생성 + 부분집합 사람 검증(HANS)"이었다.

### Gaps
- 평가자 간 일치도(Cohen's/Fleiss' κ)를 직접 보고한 대표 사례는 이번 조사 범위에서 찾지 못했다.
- Recht 부록의 추가 점검(판별기, 사람 정확도 등) 결과는 가져온 텍스트가 잘려 확인하지 못했다.

---

## Q5. 스스로 밝힌 한계, 그리고 체계적(비무작위) 라벨 노이즈와 탐지 사각지대

### Takeaway
모든 논문이 "보정 라벨도 불완전", "추정치는 하한", "원인 분리 미완"을 한계로 적었다. Confident Learning 은 이론적으로 **클래스 조건부 노이즈**(노이즈가 입력과 무관하고 참 클래스에만 의존)를 가정하며 인스턴스 의존 노이즈는 분석하지 않는다. 인스턴스 의존(체계적) 노이즈는 DNN 이 **더 쉽게 맞춰 버리고**(학습 정확도가 더 높음), 깨끗한 표본을 가려내기가 더 어렵다는 근거가 있다.

### Cited Findings
**Northcutt 2021의 한계(검증)**
- 보정 라벨은 "100% 완벽하지 않다", 전문가가 동의한 보정 중에도 틀린 것이 있다. CL 의 실패 모드(예: "부분 vs 전체" 크롭)는 드물지만 존재 — [arXiv 2103.14749](https://ar5iv.labs.arxiv.org/html/2103.14749)
- 결과는 **느슨한 하한**: 표시되지 않은 오류가 남아 있음. CIFAR-10 보정 가능 집합은 n=18 로 작아 정확도가 이산적. 사전학습 체크포인트만 평가했고, 효과가 학습셋 노이즈·검증셋 과적합·라벨 이동 민감도 중 무엇에서 오는지 가리지 못했다(향후 과제) — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)
- 권고: 보정 테스트 정확도로 모델 판단, 최소한 테스트셋 라벨은 보정, 노이즈 많은 응용에서는 저용량 모델 고려, 주석 예산을 테스트 라벨 품질에 배분, CL 로 검증 우선순위 설정 — [같은 논문](https://ar5iv.labs.arxiv.org/html/2103.14749)

**Confident Learning의 가정과 사각지대(검증)**
- 핵심 가정은 **클래스 조건부 노이즈**: 노이즈 전이가 데이터와 무관하고 참 클래스에만 의존. 논문은 이 가정이 "흔히 쓰이지만 예외가 있다"고 적고, 입력 의존(인스턴스 의존) 노이즈는 분석하지 않음 — [arXiv 1911.00068](https://ar5iv.labs.arxiv.org/html/1911.00068)
- 정리 1 은 예측 확률이 참 노이즈 비율과 맞고 노이즈 행렬이 대각 우세일 것을 요구. 이것이 없으면 라벨 노이즈와 모델 오류를 분리할 수 없음. 정리 1·2 는 충분조건일 뿐 — [같은 논문](https://ar5iv.labs.arxiv.org/html/1911.00068)
- 단어 주머니 모델이 반어(sarcasm) 리뷰를 잘 모델링하지 못해 맞는 라벨을 오류로 표시하기도 함 → **탐지 품질이 탐지에 쓴 모델의 표현력에 묶인다** — [같은 논문](https://ar5iv.labs.arxiv.org/html/1911.00068)

**체계적·인스턴스 의존 노이즈 (Chen et al. AAAI-21, 검증)**
- Clothing1M 에서 가설 검정으로 CCN 가정이 성립할 확률이 10^-21250 보다 낮다고 계산 → "CCN 가정은 Clothing1M 에서 성립하지 않는다" — [arXiv 2012.05458](https://ar5iv.labs.arxiv.org/html/2012.05458)
- IDN 생성: DNN 예측 오류가 큰(혼동이 큰) 인스턴스의 p% 라벨을 뒤집음 → "오류가 정확히 DNN 이 구별하기 어려운 클래스"인 전형적 어려운 IDN — [같은 논문](https://ar5iv.labs.arxiv.org/html/2012.05458)
- "DNN 이 IDN 을 더 쉽게 맞춘다"(같은 노이즈 비율에서 IDN 의 학습 정확도가 CCN 보다 높음), 수렴 전 최고 테스트 정확도는 IDN 에서 훨씬 낮음, 기억(memorization) 효과는 IDN 에서도 있지만 CCN 보다 약함 → 노이즈가 입력 특징과 상관돼 있어 "IDN 에서는 깨끗한 표본을 식별하기가 더 어려울 수 있다" — [같은 논문](https://ar5iv.labs.arxiv.org/html/2012.05458)
- 강건 손실은 CCN 가정에서 이론 보장을 얻은 것이고 IDN 에는 해당하지 않으며, Co-teaching 같은 표본 선택법은 CCN 에서 잘 작동한다고 서술. (CL 은 이 논문에서 언급되지 않음) — [같은 논문](https://ar5iv.labs.arxiv.org/html/2012.05458)

**실세계 사람 노이즈 (CIFAR-N, 검증)**
- 사람 주석 노이즈는 합성 벤치마크가 흔히 가정하는 클래스 의존 패턴이 아니라 **인스턴스 의존 패턴**을 따른다(정량·정성 근거). 맞는/틀린 예측의 기억 양상이 클래스 의존 합성 노이즈와 다르며, 실세계 노이즈가 "새롭고 두드러진 도전"을 부과한다 — [arXiv 2110.12088](https://arxiv.org/abs/2110.12088)
- Algan & Ulusoy(arXiv 2020, 동료 심사 학회 미표기): 특징 의존 노이즈를 "학습에 가장 어려운 경우"로 규정하고 특징 의존 노이즈 생성 프레임워크와 오염 라벨을 공개 — [arXiv 2003.10471](https://arxiv.org/abs/2003.10471)

**기타 논문의 한계(검증)**
- Gururangan: Easy 예제를 걸러내는 것은 깨끗한 해법이 아님(예: "no" 모순을 지우면 남은 데이터에 새 인공물 생김), Easy 예제에도 유효한 추론 현상(상위어 등)이 있음. 권고: 라벨 간 인공물 균형, 작업자 지시 변경, 기준선·적대 시스템으로 과대표현 휴리스틱 표시 — [arXiv 1803.02324](https://ar5iv.labs.arxiv.org/html/1803.02324)
- McCoy: contradiction·neutral 을 non-entailment 로 합침(경계 불분명), 보강 실험은 "초기 탐색", BERT 의 상대적 성공은 아키텍처보다 큰 사전학습 데이터 때문일 수 있음, 사람 결과는 부분집합만 — [arXiv 1902.01007](https://ar5iv.labs.arxiv.org/html/1902.01007)
- Beyer: 별도 한계 절 없음. 본문에서 ReaL 지표는 top-1 정밀도만 보고 재현율은 안 봄, 세분화 클래스는 비전문가에게 어려워 전문가가 필요할 수 있음("판정 불가" 오류) — [arXiv 2006.07159](https://ar5iv.labs.arxiv.org/html/2006.07159)
- Recht: 새 테스트셋이 원본보다 작고 표집 편향을 완전히 배제 못함, "선택 빈도 분석은 이미지의 무엇이 더 어렵게 만드는지 설명하지 못한다", 적응적 과적합의 모든 변형을 배제하지는 못함, 사람 정확도 실험은 예비적 — [arXiv 1902.10811](https://ar5iv.labs.arxiv.org/html/1902.10811)

### Inferences
- **CL 류 신뢰도 기반 탐지기는 체계적 라벨 노이즈에 구조적으로 약할 것이다(추론).** 근거: (a) CL 이론이 클래스 조건부 가정에 묶여 있고 인스턴스 의존 노이즈를 다루지 않음, (b) Chen 2021 에서 DNN 이 IDN 을 더 쉽게 맞추고 깨끗한 표본 식별이 더 어렵다고 보고. 특징으로 예측 가능한 규칙(예: "어떤 위치에 나타난 패턴은 늘 X 로 라벨")에서 나온 오라벨은 모델이 그 규칙을 그대로 배워 **확신 있게 원 라벨을 예측**하므로 신뢰도 낮은 예제를 찾는 탐지기에는 걸리지 않을 가능성이 크다. CL 을 IDN 에 직접 돌려 이를 실측한 논문은 이번 조사에서 확인하지 못했다(Gaps 참조).
- 따라서 체계적 오류는 **신뢰도 기반 자동 탐지가 아니라 규칙·도메인 지식 기반 감사**(Gururangan 의 PMI 단어 목록, McCoy 의 휴리스틱 템플릿처럼 "패턴을 먼저 가설로 세우고 그 패턴에 해당하는 행을 전수 집계")로 찾는 편이 이 문헌들의 방식과 맞는다.
- (이 프로젝트에 대한 시사 — 추론) SR-BH "URL 경로의 셸 명령 삽입이 CmdI 0행·SQLi/Normal 로만 라벨됨"(docs/14 §8.45)은 Chen 2021 이 말하는 인스턴스 의존·체계적 노이즈의 전형에 가깝다. 이 문헌의 서사를 따르면 기여를 다음처럼 세울 수 있다: ① 패턴 정의와 해당 행 전수 집계(발견·정량화, Gururangan·McCoy 방식) → ② 그 패턴이 왜 신뢰도 기반 탐지(예: 우리 1차 확신 오답 감사)로 드러나기 어려운지(Chen 2021, CL 가정) → ③ 보정 라벨에서 모델 간 비교 결론이 어떻게 바뀌는지(Northcutt·Beyer 방식 — 우리 E17 에서는 DistilBERT·캐스케이드의 CmdI 이득이 "유지 확인 안 됨", char-CNN 0.996 으로 교환 자체가 흐려짐 = **결론이 바뀐 사례**) → ④ 보정 규칙·스크립트 공개(`--relabel-path-cmdi`) → ⑤ 한계(1인 판정, 보정 규칙 자체의 오류 가능성). 단 이 문헌들의 최소 검증 기준은 "다수 평가자 + 명시적 합의 규칙" 또는 "규칙 생성 + 부분집합 사람 검증"이라, 규칙 기반 보정에 **표본 사람 검증**(가능하면 2인 이상)이 없으면 심사에서 가장 약한 고리가 될 것이다. T8(2인 라벨 감사) 생략 결정과 충돌하는 지점이므로, 적어도 "규칙 적용 행 무작위 표본 n개를 저자가 검토한 정밀도"를 보고하는 것을 대안으로 고려할 만하다.

### Gaps
- Confident Learning 을 인스턴스 의존·체계적 노이즈에 직접 적용해 재현율 하락을 실측한 논문은 이번 조사(검색 1회)에서 찾지 못했다. 위 "CL 의 사각지대" 주장은 CL 의 가정(검증)과 Chen 2021 의 IDN 적합 결과(검증)를 결합한 **추론**이다.
- CIFAR-N 의 기억(memorization) 결과는 초록 수준에서만 확인했고 구체 수치는 읽지 못했다.
- Algan & Ulusoy 의 특징 의존 노이즈 영향 수치는 초록만 확인했다.
- Confident Learning 본문의 뒷부분(약 82k 자, 관련 연구·결론·부록)은 읽지 않았다. 그 안에 IDN 관련 추가 논의가 있을 수 있다.
