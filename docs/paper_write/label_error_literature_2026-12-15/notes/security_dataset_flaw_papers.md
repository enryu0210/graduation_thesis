# 보안·침입탐지·웹 공격 벤치마크의 "데이터셋 결함"을 주 기여로 삼은 논문 조사

작성 2026-12-15. 표기 규칙: **[확인]** = 원문(PDF 본문·규칙 파일)을 직접 읽고 확인, **[초록·메타]** = 초록·서지·저장소 설명만 확인, **[2차]** = 검색 요약이나 제3자 설명이라 원문 미확인, **[추론]** = 내 해석.

---

## Q1. 데이터셋 결함 논문은 "이게 중요하다"를 어떻게 논증하나 (논문별 기여·구성·영향 실험·한계)

### Takeaway
대표 논문들은 거의 같은 순서를 따른다: ① 이 데이터셋이 얼마나 많이 쓰이는지 → ② 생성 파이프라인을 단계별로 해부해 결함을 찾음 → ③ 고친 판을 다시 만들어 **같은 모델을 원본·수정본에서 재학습**해 비교 → ④ "집계 지표는 그대로인데 클래스별 지표·특징 중요도·선행 연구 결론이 바뀐다"를 보여줌 → ⑤ 수정본·도구 공개와 권고. 영향은 **클래스별 F1 변화, 지름길(shortcut) 특징의 교체, 선행 논문 재현 시 결론 약화** 세 가지로 증명하고, "전체 정확도 변화"는 오히려 거의 쓰지 않는다(변하지 않기 때문).

### Cited Findings

#### (1) Engelen, Rimmer, Joosen — "Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study" (IEEE S&P Workshops 2021) [확인]
- 서지: IEEE SPW 2021, pp. 7–12, DOI 10.1109/SPW53761.2021.00009. ⚠️ 의뢰문의 "DLS 2021"과 달리, PDF 메타데이터는 **WTMC(Workshop on Traffic Measurements for Cybersecurity) 2021 카메라 레디**로 표시됨 — [dblp](https://dblp.uni-trier.de/rec/conf/sp/EngelenRJ21.html), [PDF(KU Leuven Lirias)](https://lirias.kuleuven.be/retrieve/713070)
- (a) 기여 주장 3개: ① 원본 PCAP과 특징 추출기(CICFlowMeter)를 수작업으로 분석해 공격 시뮬레이션·흐름 구성·라벨링·특징 추출·벤치마크 전 단계의 오류를 밝힘 — "전체 흐름의 25% 이상이 의미 없는 인공물, 몇몇 공격 클래스에서는 50%" ② 오류·인공물·오라벨이 ML 에 미치는 영향과 "왜 쉽게 눈치채지 못하는지" 분석 ③ 추출기를 고쳐 원본 PCAP 에서 데이터셋을 재생성·재라벨 — [PDF](https://lirias.kuleuven.be/retrieve/713070)
- 초록 핵심 수치: "원본 트래픽 트레이스의 20% 이상이 재구성 또는 재라벨됨" — [PDF](https://lirias.kuleuven.be/retrieve/713070)
- (b) 구성 순서: I 서론 → II 데이터셋·관련 연구(좋은 NIDS 데이터셋의 요건 (a)~(i) 열거: 실제성·유효성·**정확한 라벨**·다양성·정확한 구현·갱신성·재현성·공유성·문서화) → III 수동 분석과 수정(A 흐름 구성 / B 라벨링 / C 공격 시뮬레이션 / D 특징 추출(지름길 학습) / E ML 벤치마크 비판) → IV 평가(A 데이터셋 재생성 3단계 / B 실험 결과) → V 결론 — [PDF](https://lirias.kuleuven.be/retrieve/713070)
- 라벨링 결함의 정체: 원 라벨링은 **출발지·목적지 IP + 공격 시간창**만으로 붙였고 흐름 내용은 확인하지 않음 → 공격 도구가 연 연결이지만 전방 데이터 전송이 없는 흐름도 공격으로 라벨됨. 이를 "X - Attempted"라는 새 라벨로 분리("의도와 효과를 분리"). 또한 공개된 시간창이 부정확해 라벨링 재현에 튜닝이 필요했음 — [PDF](https://lirias.kuleuven.be/retrieve/713070)
- (c) 영향 실험: Original → Intermediate(TCP 꼬리 흐름 수정) → Final(페이로드 필터) 세 판에서 **같은 Random Forest(75/25 분할)** 를 재학습. 집계 지표(Accuracy·가중평균 F1)는 세 판 모두 0.99 로 **변화 없음**, 그러나 클래스별 F1 은 크게 변함: Web Brute Force 0.77→0.95, Web XSS 0.18→0.79, Bot 0.60→0.99, Infiltration 0.81→0.91. 저자 결론: "불균형 데이터셋을 집계 지표로만 분석하는 것은 부적절" — [PDF](https://lirias.kuleuven.be/retrieve/713070)
- 영향의 두 번째 증거는 **특징 중요도의 교체**: 원본에서는 RST 패킷 유무가 Bot 의 지름길이었고(실패한 연결을 Bot 으로 학습), 수정본에서는 RST 부재가 Bot 특징이 됨. Slowhttptest 는 F1 변화가 없었지만 수정 후 모델이 패킷 간 도착시간 같은 "사람이 볼 법한" 특징을 쓰기 시작함 — [PDF](https://lirias.kuleuven.be/retrieve/713070)
- 클래스 크기 변화(표 I): Web Brute Force 1,507→151, Web XSS 652→27, Bot 1,956→738, Attempted 0→447,362 — [PDF](https://lirias.kuleuven.be/retrieve/713070)
- (d) 공개: 재생성 데이터셋과 수정 추출기를 `downloads.distrinet-research.be/WTMC2021` 에 공개, 저수준 변경 문서도 함께 — [PDF 각주 1](https://lirias.kuleuven.be/retrieve/713070). 검증은 수동 분석 + 재학습 벤치마크 + 특징 중요도 분석(외부 독립 검증은 없음)
- (e) 한계 인정: "분석 결과는 사용한 ML 모델에 따라 다를 수 있다", 일부 클래스(Heartbleed·XSS·SQL·Infiltration)는 test 가 극히 작음, Web Attack-SQL 은 수정 후 12개만 남아 test 3개 모두 오답 — [PDF](https://lirias.kuleuven.be/retrieve/713070)

#### (2) Liu, Engelen, Lynar, Essam, Joosen — "Error Prevalence in NIDS datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018" (IEEE CNS 2022) [초록·메타]
- 서지: IEEE CNS 2022, pp. 254–262, DOI 10.1109/CNS56114.2022.9947235 — [CPS-VO](https://archive.cps-vo.org/node/97449)
- 주장: 공격 조율·특징 생성·문서화·**라벨링** 전 생애주기에서 다수의 미보고 오류를 발견, "이 오류들이 결과를 불안정하게 하고, 이를 벤치마크로 쓴 다수 논문의 결론에 도전한다". 권고: **모든 공개 데이터셋은 라벨링 로직을 함께 공개할 것** — [CPS-VO](https://archive.cps-vo.org/node/97449)
- 공개: 수정 라벨링 로직으로 재생성한 데이터셋 + 라벨링·벤치마크 코드(수정 CICFlowMeter 필요) — [GitHub CNS2022_Code](https://www.github.com/GintsEngelen/CNS2022_Code)
- 이 수정본(CIC-18 corrected)은 이후 Flood et al.(2024)이 "저자의 라벨링·특징 추출 수정을 검증한 뒤" CADE 재실험에 사용 — [Flood et al. PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)

#### (3) Lanvin, Gimenez, Han, Majorczyk, Mé, Totel — "Errors in the CICIDS2017 dataset and the significant differences in detection performances it makes" (CRiSIS 2022, LNCS 13857, 2023) [초록·메타]
- 서지: CRiSIS 2022, Springer LNCS 13857, pp. 18–33 — [Springer](https://link.springer.com/chapter/10.1007/978-3-031-31108-6_2), [dblp](https://dblp.org/rec/conf/crisis/LanvinGHMMT22)
- 주장(초록 수준): 라벨·캡처 결함(패킷 순서 뒤섞임, 패킷 중복, **실행됐으나 잘못 라벨된 공격**)을 보고하고, 수정이 지도학습 탐지기 성능을 어떻게 바꾸는지 측정 — [Springer](https://link.springer.com/chapter/10.1007/978-3-031-31108-6_2)
- 본문(구체 수치·공개 여부)은 HAL 이 봇 차단(Anubis)으로 막혀 확인 못 함 — [HAL](https://hal.archives-ouvertes.fr/hal-03775466)

#### (4) Arp et al. — "Dos and Don'ts of Machine Learning in Computer Security" (USENIX Security 2022) [확인]
- 원문 — [USENIX PDF](https://www.usenix.org/system/files/sec22-arp.pdf)
- (a) 기여: 보안 ML 의 일반적 함정 10개 정의(P1 표본 편향 · **P2 라벨 부정확** · P3 데이터 스누핑 · **P4 허위 상관** · P5 편향된 파라미터 선택 · P6 부적절한 기준선 · P7 부적절한 지표 · P8 기저율 오류 · P9 실험실 한정 평가 · P10 부적절한 위협 모델), 30편 유병률 조사, 4개 분야 영향 실험, 권고 — [PDF](https://www.usenix.org/system/files/sec22-arp.pdf)
- (b) 구성: 1 서론 → 2 함정(데이터 수집·라벨링 / 시스템 설계·학습 / 성능 평가 / 배치·운영 단계별로, 각 함정마다 **Description → Security implications → Recommendations** 고정 3단) → 3 유병률 분석 → 4 영향 분석 → 5 한계와 타당성 위협 → 6 관련 연구 → 7 결론 → 부록 A(완화 실험) · B(유병률 상세) — [PDF](https://www.usenix.org/system/files/sec22-arp.pdf)
- 유병률: 최근 10년 CCS·S&P·USENIX Security·NDSS 30편. 표본 편향 90%, 데이터 스누핑 73% 가 "적어도 일부 존재", **모든 논문이 최소 3개 함정** — [PDF](https://www.usenix.org/system/files/sec22-arp.pdf)
- P2 라벨 부정확의 보안적 의미: 네트워크 공격·악성코드는 신뢰할 라벨이 없어 "닭과 달걀" 문제 → 연구자들이 **신뢰할 수 없는 외부 출처(예: VirusTotal) 같은 휴리스틱으로 라벨을 얻는다**. 권고: 오탐이나 무작위 표본을 수동 조사해 라벨 검증, 강건 손실·노이즈 모델링·정제, **불확실 라벨을 test 에서 빼지 말 것**(P1·P3 변형이 됨) — [PDF](https://www.usenix.org/system/files/sec22-arp.pdf)
- (c) 영향 분석 구성: 4개 분야를 골라 각 분야에서 2~3개 함정을 재현으로 측정 — 모바일 악성코드(P1·P4·P7), 취약점 탐지(P2·P4·P6), 소스코드 저자 식별(P1·P4), 네트워크 침입탐지(P6·P9). 취약점 탐지(VulDeePecker 계열) 사례에서 특정 버퍼 크기가 거의 한 클래스에만 등장(예: 크기 32 는 116 중 99.1%) → 허위 상관(P4), 코드 조각만으로는 오버플로 여부를 판단 불가 → 라벨 부정확(P2) — [PDF](https://www.usenix.org/system/files/sec22-arp.pdf)
- 라벨 노이즈 완화 실험(부록 A): DREBIN train 라벨 9.7% 를 무작위로 뒤집자 F1 0.95→0.73, Northcutt et al.(confident learning) 정제 후 0.93. 뒤집힌 라벨의 84% 를 찾았고 원래 라벨의 0.2% 만 잘못 표시 — [PDF](https://www.usenix.org/system/files/sec22-arp.pdf)
- (e) 한계: 유병률 표본 선정이 편향에서 완전히 자유롭지 않음, 함정은 본문·산출물에서 명확할 때만 계상(보수적), 영향 분석 4편은 **저자들이 연구해 온 분야에서 골랐다는 편향** 인정, 표본 편향·라벨 부정확·실험실 한정은 항상 막을 수는 없다 — [PDF](https://www.usenix.org/system/files/sec22-arp.pdf)

#### (5) Flood, Engelen, Aspinall, Desmet — "Bad Design Smells in Benchmark NIDS Datasets" (IEEE EuroS&P 2024) [확인]
- 서지: EuroS&P 2024, pp. 658–675 — [dblp](https://dblp.org/rec/conf/eurosp/FloodEAD24.html), [저자 PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf). Best Paper 수상 언급은 검색 요약에만 있고 원문 확인 못 함 [2차]
- (a) 기여 5개: Dataset Analysis(7개 데이터셋·65+ 공격 클래스 분석 방법론) / Design(6개 "데이터 설계 냄새") / Prevalence(냄새별 경량 휴리스틱) / **Impact(38편 조사 + 4편 재현)** / Recommendations — [PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)
- 6개 냄새: 빈약한 다양성 · 고의존 특징 · **불명확한 정답(unclear ground truth)** · 트래픽 붕괴 · 인공적 다양성 · **잘못된 라벨**. 대상: CIC-IDS2017·CSE-CIC-IDS2018·ISCX2012·UNSW-NB15·TON_IoT·Bot-IoT·CTU-13 — [PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)
- (b) 구성이 특이하다: **영향(3장)을 먼저, 측정(4~5장)을 나중에** 둠. 1 서론 → 2 배경(데이터셋 소개) → 3 냄새와 하류 영향(3.1 LUCID / 3.2 AJSMA / 3.3 도메인 적응 / 3.4 CADE / 3.5 38편의 잠재 편향 — 각 사례 끝에 "Bad Smell N" 상자로 일반화) → 4 냄새 찾기(4.1 수동 / 4.2 자동 휴리스틱) → 5 결과 → 6 권고 → 7 관련 연구 → 8 한계 → 9 결론 — [PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)
- (c) 영향 증명 방식 = **선행 논문의 결론이 데이터 인공물에 기대고 있음을 재현으로 보이기**: CADE(개념 표류 탐지)는 수정된 CIC-18 에서 Timestamp 를 빼고 재실행하면 원 설정 외 모든 설정에서 성능 심하게 하락; AJSMA(적대적 섭동)는 UNSW-NB15 의 프로토콜·TTL 인공물 때문에 "사소한 공격"으로 능가 가능; LUCID 는 데이터 설계 때문에 복잡한 구조가 정당화되지 않음; 도메인 적응(ADA)은 UNSW-NB15 클래스 간 개념이 흐려 일반화 평가에 부적합. 또한 "단일 특징으로 완벽 분류가 흔하다"(예: CIC-17 Heartbleed 흐름의 72.7% 가 Total Length Fwd Packet=7920, 수정본에서는 100%) — [PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)
- Bad Smell 3(불명확한 정답) 정의: "라벨링 로직이 불분명해 배경 서비스를 이유 없이 공격으로 라벨 → 연구자가 생각하는 클래스 내용과 실제 내용이 어긋남". Bad Smell 4(잘못된 라벨): "서로 다른 연구자가 **서로 다른 일부 라벨 문제를 발견하면 벤치마크가 일관성을 잃어** 기법 간 직접 비교가 어려워진다" — [PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)
- 대조군: 같은 휴리스틱을 일반 표형 이상탐지 데이터셋에 적용하면 점수가 훨씬 좋음 → 문제는 NIDS 데이터셋 특유 — [PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)
- (d) 공개: 휴리스틱 도구·실험 노트북 `https://github.com/DataBadSmells`. 검증: 여러 저자가 교차 확인 — [PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)
- (e) 한계: "냄새"는 지표일 뿐 연구를 무효화하지 않음(사례 논문의 방법론을 부정하지 않는다고 명시), 일부 기준이 주관적, 휴리스틱은 오탐 가능, **데이터셋 저자에게 검증을 요청하지 않음**, PCAP 과 특징 집합이 모두 있는 데이터셋만 분석 가능 — [PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)

#### (6) 웹/HTTP 쪽: SR-BH 2020 과 그 재가공 연구 [초록·메타 / 2차]
- SR-BH 2020 원 논문: Sureda Riera et al., "A new multi-label dataset for Web attacks CAPEC classification using machine learning techniques", *Computers & Security* 120 (2022) 102788 — [CORE](https://core.ac.uk/works/140940209), [SC-SecMHAD 저장소의 인용](https://github.com/ephraimabotsi/SC-SecMHAD-preprocessing). (의뢰문의 *Sustainability* 2020 체계적 문헌고찰은 이번에 확인하지 못함)
- 수집·라벨링: 인터넷에 노출된 WordPress(매일 초기화) 앞에 **ModSecurity + CRS 3.3.0 을 탐지 전용 모드**로 두고 12일(2020년 7월) 수집, 907,814 요청(정상 525,195 · 이상 382,619), 라벨 = "ModSecurity 가 부여한 CAPEC 라벨", 저자들은 "수동·반수동 분석으로 검증"했다고 하나 **상세 미기재** — [COMIDDS 리뷰](https://fkie-cad.github.io/COMIDDS/content/datasets/sr_bh_2020)
- 제3자 리뷰가 지적한 문제: CSV 헤더의 "248 - Command Injection" 이 공식 12개 클래스 목록에 없음(라벨 목록 불일치), `http_status_message` 가 모든 공격에서 "Not Found" → 응답 필드 누설, 수동 검증 문서화 부실 — [COMIDDS 리뷰](https://fkie-cad.github.io/COMIDDS/content/datasets/sr_bh_2020)
- WAMM(Osama et al., *IEEE Access* 14, 2026, pp. 61512–61527, DOI 10.1109/ACCESS.2026.3685450): 정상 525,195건 다수가 "구조적으로 중복이거나 **공격 페이로드가 박힌 채 오라벨**", Qwen3-8B 가 정상 라벨 48,522건을 악성으로 지목(전문가가 모두 동의했다고 기술), CAPEC-194(Fake Source) 클래스가 실은 SSRF, CAPEC-33·16·274 는 요청 단위 지표가 없음. 검증 = 정규식 127개 + LLM 합의 + 300+ 표본 수동 검토 — [WAMM 저장소](https://github.com/CyShield-Security-R-D/WAMM-Dataset-Repository) [2차: 저장소 README 기준, 논문 본문 미확인]
- SC-SecMHAD 전처리(Abotsi et al., *Computer Networks* 투고 중): 두 번 URL 디코딩한 문자열이 공격 서명과 맞는 Normal 레코드 30,129건 제거 — **OS 명령 주입 22,746** · SQLi 5,807 · 스크립트 주입 1,506 · 경로 탐색 70. 제거분 200건 무작위 수동 검토에서 200건 모두 공격 페이로드(정밀도 1.00, Wilson 95% 0.981–1.000). 같은 문자열에 라벨이 둘인 충돌 2,171건도 제거 — [SC-SecMHAD 저장소](https://github.com/ephraimabotsi/SC-SecMHAD-preprocessing) [2차: README 기준]
- CSIC 2010 에 대한 비판은 라벨보다 **범위**에 집중: 단일 도메인·단일 컴퓨터 트래픽, 공격 종류가 매우 제한적 — [Nested MIL 논문(arXiv 2002.04059)](https://arxiv.org/pdf/2002.04059); 데이터셋 자체가 자동 생성 요청 — [CSIC 공식 페이지](https://www.tic.itefi.csic.es/dataset/)

#### (7) 규칙 기반 IDS/WAF 를 정답으로 쓸 때의 사각지대
- Ficke, Schweitzer, Bateman, Xu, "Analyzing Root Causes of Intrusion Detection False-Negatives: Methodology and Case Study"(arXiv 2019): Snort 와 실제 공격 데이터셋으로 오탐(놓침)의 근본 원인을 분석 — [arXiv](https://arxiv.org/abs/1909.08725) [초록]. 검색 요약에 따르면 악성 태그 62건 중 Snort 경보는 4건뿐, 데이터셋 논문에 기술된 공격이 태그되지 않음 → 정답 신뢰성 우려 — [arXiv PDF](https://arxiv.org/pdf/1909.08725) [2차: 수치는 검색 발췌, 본문 미확인]
- Lucz & Forstner(2025, *Data* 10(11):186)는 WAF 유래 데이터셋의 사각지대를 **한계 절에서 명시**: "ModSecurity 가 탐지하지 못한 악성 요청은 제외된다", 규칙 7개를 고객 불만으로 비활성화해 그 위반은 통계에 없음, 응답 기반 매치(200 OK) 제거, 설정이 다르면 같은 규칙 적중에도 응답 코드가 달라짐, 단일 WordPress 서버라 일반화 제한. 단 라벨 오탐 분석은 없음 — [MDPI](https://www.mdpi.com/2306-5729/10/11/186)

### Inferences
- [추론] 결함 논문의 "중요성" 논증은 세 층으로 쌓인다: **(i) 규모**(재라벨 비율, 영향받는 클래스 비율), **(ii) 하류 영향**(같은 모델 재학습 시 클래스별 F1·특징 중요도 변화, 또는 선행 연구 결론 재현 실패), **(iii) 확산성**(이 데이터셋을 쓴 논문 수, 이 결함을 언급한 논문이 없음). Engelen 2021 은 (i)+(ii), Flood 2024 는 (ii)+(iii) 를 주력으로 삼았다.
- [추론] "집계 지표는 안 변하고 클래스별·특징 수준에서만 변한다"는 결과도 **충분히 논문 기여로 인정**됐다(Engelen 2021 표 II). 따라서 우리 E17 처럼 "보정 라벨에서 이득이 유지 확인 안 됨"이라는 음성 결과도, "원 라벨에서 관찰된 SQLi→CmdI 이득이 라벨 인공물이었다"로 서술하면 Flood 의 "선행 결론이 인공물에 기댐" 틀과 같은 구조가 된다.
- [추론] Flood 2024 의 Bad Smell 4 경고("서로 다른 연구자가 서로 다른 일부 라벨 문제를 고치면 벤치마크가 갈라진다")는 SR-BH 에 이미 현실화돼 있다 — WAMM(LLM 재라벨)·SC-SecMHAD(서명 필터) · 우리(경로 CmdI) 가 각자 다른 부분을 고쳤다. 논문에서 이 점을 짚으면 "왜 수정 규칙을 공개해야 하는가"의 근거가 된다.

### Gaps
- Lanvin et al.(CRiSIS 2022)의 구체 수치·수정본 공개 여부: HAL 접근 차단·Springer 유료로 본문 미확인.
- Liu et al.(CNS 2022) 본문의 구성·수치: 초록과 저장소만 확인.
- SR-BH 원 논문(*Computers & Security* 2022) 본문: Reunir·ResearchGate 모두 403. 원 저자가 CRS 규칙 → CAPEC 라벨 매핑을 어떻게 했는지, 패러노이아 레벨이 몇이었는지 원문 확인 못 함(아래 Q4 의 CAPEC 태그 분석은 규칙 파일에서 역추적한 추론).
- 의뢰문의 Riera et al. *Sustainability* 2020 체계적 문헌고찰은 이번 조사에서 확인하지 못함.
- "IDS 경보로 붙인 라벨이 하류 모델에 주는 편향"을 **정량화한** 논문은 찾지 못함(가장 가까운 것이 Ficke et al. 사례 연구와 Lucz & Forstner 한계 절).
- Flood 2024 Best Paper 수상 여부는 원문 미확인.

---

## Q2. 수정본·도구를 공개하는가, 어떻게 검증하는가

### Takeaway
주요 결함 논문은 **수정된 데이터셋 + 수정 도구(라벨링·특징 추출 코드)**를 함께 공개하는 것이 표준이고, 검증은 대부분 "저자 수동 검토 + 재학습 벤치마크 + 특징 중요도"의 자체 검증이다. 원 데이터셋 저자나 독립 2인 판정으로 검증한 사례는 이번 조사 범위에서 보이지 않았다.

### Cited Findings
- Engelen 2021: 재생성 CICIDS2017 + 수정 CICFlowMeter + 저수준 변경 문서를 공개(`downloads.distrinet-research.be/WTMC2021`). 검증 = 수동 분석 + RF 재학습 + 특징 중요도 — [PDF](https://lirias.kuleuven.be/retrieve/713070)
- Liu et al. 2022: 수정 라벨링 로직 데이터셋 + 라벨링·벤치마크 연구 코드 공개, "라벨링 로직 공개"를 권고 — [GitHub](https://www.github.com/GintsEngelen/CNS2022_Code), [CPS-VO](https://archive.cps-vo.org/node/97449)
- Flood 2024: 휴리스틱 도구·노트북 공개, 여러 저자 교차 확인, **데이터셋 저자에게 검증 요청은 안 함**(한계로 명시). 타인의 수정본(Liu et al. CIC-18)을 쓸 때 "저자의 수정을 검증한 뒤" 사용 — [PDF](https://detlearsom.github.io/pubs/BadSmells-EuroSP24-finaldraft.pdf)
- Arp 2022: 라벨 검증 권고 = 오탐·무작위 표본 수동 조사, 불확실 라벨을 test 에서 제거하지 말 것 — [PDF](https://www.usenix.org/system/files/sec22-arp.pdf)
- SR-BH 재가공: SC-SecMHAD 는 필터 제거분 200건 무작위 표본 수동 검토로 정밀도(Wilson 구간) 보고 + 분할 ID 공개 — [GitHub](https://github.com/ephraimabotsi/SC-SecMHAD-preprocessing); WAMM 은 정규식·LLM 합의·300+ 수동 검토 + 재가공 데이터셋 공개 — [GitHub](https://github.com/CyShield-Security-R-D/WAMM-Dataset-Repository) [2차]
- Lucz & Forstner 2025: 데이터 Zenodo 공개, 서버 설정 파일을 GitHub·Zenodo 로 제공 — [MDPI](https://www.mdpi.com/2306-5729/10/11/186), [Zenodo](https://zenodo.org/records/17178461)

### Inferences
- [추론] 우리 쪽에 최소한 필요한 것: ① 보정 규칙(경로 셸 명령 → CmdI)을 **코드로 공개**(`cross_validate.py --relabel-path-cmdi` · `relabel_eval.py --audit`), ② 영향받는 행 목록/개수, ③ 무작위 표본 수동 검토 결과(SC-SecMHAD 처럼 정밀도 + Wilson 구간)를 붙이면 검증 수준이 동급 연구와 맞춰진다. 2인 판정이 없다는 점은 Flood 처럼 한계 절에 명시하면 된다(동급 논문도 독립 검증 없이 게재됨).

### Gaps
- 원 데이터셋 저자의 반론·정정(예: CIC 측 응답) 사례는 찾지 못함.

---

## Q3. SR-BH 의 "URL 경로 셸 명령이 CommandInjection 으로 라벨되지 않는" 문제를 보고한 선행 연구가 있는가

### Takeaway
**찾지 못했다.** SR-BH 라벨 노이즈를 다룬 제3자 작업(WAMM, SC-SecMHAD, COMIDDS 리뷰)은 있지만, 모두 "정상 라벨에 공격 페이로드가 섞임"·"라벨 목록 불일치"·"응답 필드 누설" 수준이고, **경로(path)에 든 셸 명령이 CmdI 로 한 번도 라벨되지 않는다는 위치 기반 체계적 결함**과 그 원인(CRS 932 규칙의 검사 대상)을 짚은 자료는 이번 검색 범위에서 없었다.

### Cited Findings
- 경로 CmdI 라벨 문제를 다룬 출처를 검색했으나, SR-BH 를 경로 라벨링 문제로 비판한 자료는 나오지 않음(확장 검색 1회 + 관련 저장소 3곳 확인) — 근거 저장소: [WAMM](https://github.com/CyShield-Security-R-D/WAMM-Dataset-Repository), [SC-SecMHAD](https://github.com/ephraimabotsi/SC-SecMHAD-preprocessing), [COMIDDS](https://fkie-cad.github.io/COMIDDS/content/datasets/sr_bh_2020)
- 가장 가까운 관찰: SC-SecMHAD 의 Normal 필터가 **OS 명령 주입 패턴 22,746건**을 정상 라벨에서 걷어냄 — 정상 라벨에 명령 주입이 대량으로 숨어 있다는 독립 증거. 단 저장소는 경로 기반 라벨링을 따로 논하지 않으며, 입력을 메서드+경로+쿼리+본문으로 만든다고만 기술 — [SC-SecMHAD](https://github.com/ephraimabotsi/SC-SecMHAD-preprocessing)
- WAMM: 정상 라벨 48,522건이 악성으로 재판정, "공격 페이로드가 박힌 오라벨" — 위치(경로/인자) 구분은 언급 없음 — [WAMM](https://github.com/CyShield-Security-R-D/WAMM-Dataset-Repository)
- 우리 프로젝트 내부 측정(참고, 외부 출처 아님): 경로 셸 명령 행의 원 라벨은 CmdI 0행 · SQLi 17,643 · Normal 8,711 (docs/14 §8.45)

### Inferences
- [추론] 우리 발견은 **선행 보고가 없는 신규 관찰**로 서술할 수 있다. 단 "최초"라고 단정하기보다 "공개 문헌·저장소 검색 범위(2026-12)에서 보고를 찾지 못함"이라고 적는 것이 안전하다.
- [추론] SC-SecMHAD 의 22,746건과 우리 Normal 8,711건은 겹칠 가능성이 높지만, 정의(디코딩 서명 매치 vs 경로 위치)와 중복 제거 기준이 달라 직접 비교 불가.
- [추론] 차별점: 다른 재가공 작업은 "개별 행이 틀렸다"를 고쳤고, 우리 것은 **"왜 이 위치에서는 체계적으로 틀릴 수밖에 없는가"(라벨러 = CRS 규칙의 검사 대상 변수)**를 설명한다 — Engelen 2021 의 "라벨링 로직 자체(IP+시간창)가 흐름 내용을 보지 않는다"와 같은 유형의 기여다.

### Gaps
- SR-BH 원 논문 본문을 못 읽어 원 저자가 경로 라벨링 한계를 스스로 언급했는지 확인 못 함.
- Google Scholar 전문 검색(인용 논문 본문)은 도구 제약으로 하지 못함 — 인용 논문 중 본문 한 구석에 언급이 있을 가능성은 배제 못 함.

---

## Q4. OWASP CRS 3.3.0 의 932xxx(RCE/명령 주입) 규칙은 URI 경로(REQUEST_FILENAME 등)를 검사하는가

### Takeaway
**검사하지 않는다.** v3.3.0 태그의 `REQUEST-932-APPLICATION-ATTACK-RCE.conf` 에서 명령 주입 규칙은 전부 `REQUEST_COOKIES | REQUEST_COOKIES_NAMES | ARGS_NAMES | ARGS | XML:/*` (일부 `ARGS` 만, `FILES`·`X-Filename` 헤더)를 대상으로 하며, `REQUEST_FILENAME`·`REQUEST_URI`·`REQUEST_URI_RAW`·`REQUEST_BASENAME` 을 대상으로 하는 932 규칙은 **0개**다. 유일한 예외는 Shellshock 규칙 932170 이 `REQUEST_LINE` 을 보지만 패턴이 `^\(\s*\)\s+{`(줄 맨 앞의 `() {`)라 경로 안 셸 명령에는 걸리지 않는다. 반면 SQLi(942101, libinjection on `REQUEST_BASENAME`, PL3)·PHP 주입(933xxx, `REQUEST_FILENAME`)·XSS(941110)·경로 탐색(930xxx, `REQUEST_URI`)은 경로를 본다.

### Cited Findings
- 932 규칙 변수 대상(v3.3.0 원본 규칙 파일 직접 확인) — [REQUEST-932 (v3.3.0)](https://github.com/coreruleset/coreruleset/blob/v3.3.0/rules/REQUEST-932-APPLICATION-ATTACK-RCE.conf):
  - PL1: 932100·932105·932110·932115·932120·932130·932140·932150·932160 → `REQUEST_COOKIES|!REQUEST_COOKIES:/__utm/|REQUEST_COOKIES_NAMES|ARGS_NAMES|ARGS|XML:/*` (메시지: Unix/Windows Command Injection, PowerShell, Unix Shell Expression, FOR/IF, Direct Unix Command Execution, Unix Shell Code)
  - PL1: 932170 → `REQUEST_HEADERS|REQUEST_LINE`, `@rx ^\(\s*\)\s+{` (Shellshock CVE-2014-6271) / 932171 → `ARGS_NAMES|ARGS|FILES_NAMES` (Shellshock)
  - PL1: 932180 → `FILES|REQUEST_HEADERS:X-Filename|X_Filename|X-File-Name` (Restricted File Upload)
  - PL2: 932200 → 쿠키·ARGS 계열 (RCE Bypass Technique)
  - PL3: 932106 → 쿠키·ARGS 계열 (Unix Command Injection) / 932190 → `ARGS` (Wildcard bypass)
  - 파일 전체에서 `REQUEST_FILENAME` 출현 횟수 = 0
- 경로를 보는 다른 계열(같은 v3.3.0, 직접 확인):
  - 942101 `SecRule REQUEST_BASENAME "@detectSQLi"`(libinjection SQLi), 태그 `paranoia-level/3`, `capec/1000/152/248/66` — [REQUEST-942 (v3.3.0)](https://github.com/coreruleset/coreruleset/blob/v3.3.0/rules/REQUEST-942-APPLICATION-ATTACK-SQLI.conf)
  - 933150·933151·933160·933161·933180·933210 → 대상에 `REQUEST_FILENAME` 포함(PHP 함수명·호출 패턴), 933150 은 PL1 — [REQUEST-933 (v3.3.0)](https://github.com/coreruleset/coreruleset/blob/v3.3.0/rules/REQUEST-933-APPLICATION-ATTACK-PHP.conf)
  - 941110(XSS `<script>`) → `REQUEST_FILENAME` 포함, PL1 — [REQUEST-941 (v3.3.0)](https://github.com/coreruleset/coreruleset/blob/v3.3.0/rules/REQUEST-941-APPLICATION-ATTACK-XSS.conf)
  - 930100(`REQUEST_URI_RAW`)·930110(`REQUEST_URI`)·930130(`REQUEST_FILENAME`, restricted files) — [REQUEST-930 (v3.3.0)](https://github.com/coreruleset/coreruleset/blob/v3.3.0/rules/REQUEST-930-APPLICATION-ATTACK-LFI.conf)
- CAPEC 태그(규칙 파일 집계, 직접 확인): 932 = `capec/1000/152/248/88` 15개, 942 = `capec/1000/152/248/66` 49개, 933 = `capec/1000/152/242` 16개, 941 = `capec/1000/152/242`(26)·`…/242/63`(4), 930 = `capec/1000/255/153/126` 4개 — 위 규칙 파일들
- SR-BH 는 CRS 3.3.0 탐지 전용 모드로 수집, 라벨은 ModSecurity 가 부여한 CAPEC — [COMIDDS](https://fkie-cad.github.io/COMIDDS/content/datasets/sr_bh_2020)

### Inferences
- [추론] **원인 설명이 성립한다**: SR-BH 라벨러(CRS 3.3.0)에서 명령 주입(CAPEC 88) 라벨을 낼 수 있는 규칙은 경로를 보지 않으므로, 경로에 든 셸 명령은 **구조적으로 CmdI 라벨을 받을 수 없다**. 그런 요청이 SQLi 로 라벨된 것은 경로를 보는 942101(libinjection, `REQUEST_BASENAME`)이나 쿼리/본문의 다른 SQLi 적중 때문일 수 있고, Normal 로 남은 것은 어떤 규칙도 경로를 보지 않아 적중이 없었기 때문으로 보인다. 단 942101 은 PL3 이므로 SR-BH 수집 시 패러노이아 레벨이 3 이상이었는지 확인해야 이 경로가 실제 원인인지 확정된다(원 논문 미확인 → 검증 필요).
- [추론] SR-BH CSV 헤더의 "248 - Command Injection" 은 CRS 태그 계층(`152/248/66`, `152/248/88`)에서 온 **상위 CAPEC 노드**로 보인다. 즉 SQLi 규칙(66)도 248 경로를 태그에 갖고 있어, 다중 라벨 펼침 방식에 따라 SQLi 행에 248 이 같이 붙었을 수 있다 — COMIDDS 의 "248 이 공식 목록에 없다" 지적의 가능한 설명. 원 논문으로 확인 필요.
- [추론] SR-BH 의 `CodeInjection`(242) 클래스는 CRS 상 **PHP 주입(933)과 XSS(941) 둘 다** 242 태그를 가지므로 두 계열이 섞였을 수 있다(프로젝트 메모의 "XSS 아님 — PHP 코드 주입 탐침" 관찰과 모순은 아니나, 규칙 수준에서는 XSS 도 242 로 들어갈 수 있다).
- [추론] 이 결과는 "규칙 기반 WAF 를 정답으로 쓰면 **규칙의 검사 대상 변수 = 라벨의 관측 범위**가 된다"는 일반 명제의 구체 사례다. Arp P2 가 말한 "신뢰할 수 없는 외부 출처로 라벨링"과 Flood 의 "불명확한 정답"을 웹 WAF 영역에서 규칙 단위로 실증한 것으로 서술 가능.

### Gaps
- SR-BH 수집 당시의 CRS 패러노이아 레벨·제외 규칙·ModSecurity 버전은 원 논문 본문을 못 읽어 미확인 — 942101(PL3)이 실제 작동했는지가 여기에 달림.
- CRS 3.3.x 이후 버전(3.3.2~3.3.5, 4.x)에서 932 대상 변수가 바뀌었는지는 이번에 확인하지 않음(SR-BH 는 3.3.0 이므로 판정에는 불필요).
- Lucz & Forstner 데이터셋(CRS 3.2.3)으로 같은 현상(경로 셸 명령의 rule ID 분포)을 교차 확인할 수 있으나 데이터는 내려받지 않음. 이 데이터셋은 요청별로 적중 rule ID(`[id "..."]`, `[msg]`, `[tag]`)를 보존한다 — [MDPI](https://www.mdpi.com/2306-5729/10/11/186)
