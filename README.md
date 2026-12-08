# 미분양 주택현황 분석 스튜디오 · unsold-housing-analyzer

**CSV 한 장이 곧 원장(元帳)이 됩니다.** 국토교통부·KOSIS 형식의 미분양 주택현황 CSV를 올리면
정제 → 품질검증 → 기술통계 → EDA → 시계열 → 지역 → 지도 → SQL → 인사이트까지 한 화면에서 끝나고,
같은 데이터로 인쇄용 보고서(PDF·Excel·HTML)를 파이프라인이 만들어 줍니다.

- 라이브: <https://changgi.github.io/unsold-housing-analyzer/>
- 소스: <https://github.com/changgi/unsold-housing-analyzer>
- 화면: 단일 HTML + `vendor/` · 서버 불필요 · 데이터는 브라우저 밖으로 나가지 않음

![대시보드](snapshots/app-dashboard-1920.png)

---

## 1. 한 화면에 담긴 것

| # | 탭 | 하는 일 |
| --- | --- | --- |
| 1 | 대시보드 | KPI(최신월 전국·MoM·YoY·최다 시군구) + 추이·순위·히트맵·상관·트리맵 |
| 2 | 데이터 품질 | 결측·중복·이상치(IQR)·타입 추론·전처리 로그 |
| 3 | 통계 분석 | 기술통계·분포·정규성·상관·회귀 요약 |
| 4 | EDA | 14종 시각화(막대·선·히트맵·트리맵·선버스트·레이더·캘린더 등) |
| 5 | 시계열 | MoM/YoY·이동평균·계절성·누적 |
| 6 | 지역 분석 | 시도 순위·점유율·Top/Bottom N·12개월 증감 |
| 7 | 지도 | 시도 Choropleth(호수·MoM·점유율 × 월) — 경계 파일 로컬 |
| 8 | SQL 분석 | DuckDB-WASM 콘솔, 예제 6종(순위·추이·윈도 함수 MoM/YoY·Top20·증감·이상치) |
| 9 | 원본 데이터 | 정제 결과 표, 정렬·검색·페이지 |
| 10 | 인사이트 | 규칙 기반 자연어 해설(증가/감소·집중도·이상치) |

공통 기능: 필터(기간·지역·세부지역·집계 단위)와 **프리셋 저장**, 정제 CSV·Excel·HTML 리포트·
PDF(인쇄)·대시보드 스크린샷 PNG 내보내기.

## 2. 왜 브라우저 안에서만 계산하나

미분양 통계는 기관·업무 맥락에서 다뤄지는 경우가 많고, 업로드한 파일이 외부로 나가는 순간
되돌릴 수 없습니다. 그래서 이 도구는 **서버가 없습니다**.

- CSV는 `FileReader`로 읽어 메모리에서만 처리합니다(네트워크 요청 0).
- 라이브러리 6종(Bootstrap·Plotly·PapaParse·SheetJS·Font Awesome·지도 경계)을 `vendor/`에 고정해
  CDN이 막힌 망분리 PC에서도 화면이 그대로 뜹니다.
- SQL 콘솔의 DuckDB-WASM만 그 탭을 처음 열 때 한 번 내려받습니다(인터넷 필요).
- 결과물(보고서·CSV·PNG·PDF)은 모두 브라우저가 직접 만들어 내려받기로 줍니다.

## 3. 구조

```
unsold-housing-analyzer/
├── index.html                 # 화면 (앱 로직 포함, 외부 CDN 0)
├── vendor/                    # 라이브러리 고정: plotly·bootstrap·papaparse·xlsx·fontawesome·지도 경계
├── analyze.py                 # 파이프라인: Polars → DuckDB → Plotly → Excel/PDF/HTML
├── data/sample_unsold_housing.csv   # 합성 샘플(2,124행 · 36개월 · 17개 시도)
├── scripts/
│   ├── e2e_check.py           # Playwright 실조작 22항목
│   ├── parity_check.py        # 화면 KPI ↔ 파이프라인 계산 대조
│   ├── audit_local.sh         # 로컬 서버 + design-17 감사
│   ├── make_og.py             # 공유 카드·아이콘
│   ├── make_demo_sample.py    # 시연용 합성 샘플(실제 통계의 모양)
│   ├── rebuild_page.py        # 회수본 → 배포본 head/랜딩/푸터 재조립(1회 실행 기록)
│   └── patch_design.py        # 타이포·터치·대비 패치(1회 실행 기록)
├── harness/check.py           # 출시 전 점검 H1~H7
├── skill/SKILL.md             # 새 데이터·지표·탭을 붙이는 절차
├── tests/                     # pytest 17건 (적재·정규화·집계·시각화·내보내기·CLI)
├── Dockerfile · docker-compose.yml   # 파이프라인 + 화면 서빙
└── requirements.txt
```

## 4. 실행

### (1) 화면만 (설치 0)

```bash
python -m http.server 8080      # 이 폴더에서
# → http://localhost:8080  →  CSV를 끌어다 놓거나 "합성 샘플 데이터로 체험하기"
```

### (2) 파이프라인

```bash
pip install -r requirements.txt
python analyze.py 미분양_주택현황.csv --out out
python analyze.py --out out --skip sweetviz,profile,ge,png   # 가벼운 실행
```

산출물: `analysis_report.html`(인터랙티브) · `analysis_report.pdf`(인쇄용) · `analysis.xlsx`(5시트) ·
`ge_validation.json` · `sweetviz_report.html` · `profiling_report.html` · `charts/*.png` · `README.md`(산출물 색인).

### (3) Docker

```bash
mkdir -p data && cp 미분양_주택현황.csv data/
docker compose up --build
# → http://localhost:8080 (화면) · /out/ (산출물)
```

## 5. 검증

```bash
python -m pytest                 # 17 passed
python scripts/e2e_check.py      # 22/22 (실브라우저·10탭·지도·SQL·프리셋·내보내기)
python scripts/parity_check.py   # 화면 KPI ↔ 파이프라인 숫자 일치
python harness/check.py --with-e2e --with-parity --with-audit
bash scripts/audit_local.sh      # design-17
```

| 게이트 | 결과 |
| --- | --- |
| design-17 | **100.0 A+** (1920·390, P0 게이트 OK) |
| 가로 넘침 | 0px / 0px (랜딩·앱 화면 모두) |
| 콘솔·페이지 오류 | 0 |
| UI Craft | 100.0 A+ (strict) |
| 단위 테스트 | 17 passed |
| 실조작 | 22/22 |
| 화면↔보고서 | 최신월 전국·MoM·YoY·최다 시군구 일치 |

### 화면과 보고서가 같은 숫자를 말하게

같은 CSV를 브라우저와 파이썬 두 길로 통과시켜 KPI를 비교합니다.

```
  ✓ 최신월 전국: 파이프라인 143,752 · 화면 143752.0
  ✓ MoM(%): 파이프라인 +6.24 · 화면 MoM +6.2%
  ✓ YoY(%): 파이프라인 +86.54 · 화면 +86.5%
  ✓ 최다 시군구: 거제시 53,478호
PASS — 화면과 보고서가 같은 숫자를 말한다
```

## 6. 데이터 형식

- KOSIS 원본(22열)과 간이 4열(`지역, 세부지역, 기간, 값`) 모두 자동 인식
- 인코딩 UTF-8/CP949/EUC-KR 자동, 기간 `2023-01-01`/`202301`/`2023-01` 정규화
- 신구 행정구역명 정규화(강원도/강원특별자치도, 전북/전북특별자치도 등)
- 시도 합계행(`세부지역=계`)과 시군구 행을 구분해 이중 집계를 막습니다

**샘플은 합성 데이터입니다.** 구조 체험용 난수 생성물이며 실제 통계가 아닙니다
(`meta.is_sample` → 화면·보고서에 "합성 샘플" 표시).

## 7. 한계

- DuckDB SQL 콘솔은 첫 진입 시 CDN에서 엔진을 받습니다(망분리 환경에서는 이 탭만 비활성).
- 지도는 2013년 통계청 경계(단순화본)입니다. 최신 행정구역 개편은 반영되지 않았습니다.
- PDF 출력은 브라우저 인쇄 또는 `analyze.py`(fpdf2) 두 경로이고, 폰트가 없으면 한글이 빠질 수 있습니다.
- 10만 행을 넘으면 브라우저 메모리 사용이 커집니다(파이프라인은 영향 없음).

## 8. 출처

- 원본: 2026-07-14 세션의 「미분양 주택현황 분석 스튜디오」(단일 HTML + `analyze.py`)
- 시도 경계: [southkorea/southkorea-maps](https://github.com/southkorea/southkorea-maps) (통계청 2013, 단순화)
- 공식 수치는 국토교통부 통계누리·KOSIS를 확인하세요.
- 라이선스: MIT (© 2026 송창기)

<!-- handoff:start -->
## 이어서 분석 — 제품군 연계 (`hub-nav` · `?q=` · `?inspect=`)

이 사이트는 `hub/hub-nav.js`(제품군 **G4**)를 쓰고, 아래 형제 도구로 맥락을 넘긴다.
미분양 원장 분석 → 같은 지역 사업 검색 · 수요 곡면.

| 도구 | 주소 | 넘기는 값 |
|---|---|---|
| regional-balance-finder | https://regional-balance-finder.archives.ai.kr/ | `?q=<세부지역>` |
| econ-math-atlas | https://changgi.github.io/econ-math-atlas/ | `-` |

받는 쪽 규칙은 같다 — `?q=<문구>`는 120자로 자르고 제어문자를 지운 뒤 화면에는 `textContent`로만 넣는다.
검색·필터가 있는 도구는 그 문구로 바로 좁히고, 없으면 「이어받은 질의」로만 남긴다.
`?inspect=<값>`은 그 도구의 특정 구역·샘플·실험실을 바로 연다.
<!-- handoff:end -->
