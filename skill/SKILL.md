---
name: unsold-housing-analytics
description: 미분양 주택현황 CSV를 정제·검증·분석·보고서까지 한 번에 처리하는 절차. 새 데이터 형식·지표·탭을 추가하거나, 화면과 보고서 숫자가 어긋날 때, 다른 주택 통계(입주물량·거래량)로 확장할 때 읽는다.
---

# 미분양 주택현황 분석 — 적용·운영 절차

## 언제 쓰나

- 국토교통부·KOSIS 형식 미분양 CSV를 새로 받아 분석할 때
- 화면(브라우저)과 파이프라인(Python)의 숫자가 다를 때
- 새 지표·탭·보고서 항목을 추가할 때

## 두 길, 하나의 답

| 길 | 위치 | 역할 |
| --- | --- | --- |
| 화면 | `index.html` (단일 파일 + `vendor/`) | 브라우저에서 정제·검증·차트·지도·SQL·내보내기 |
| 파이프라인 | `analyze.py` (Polars → DuckDB → Plotly → Excel/PDF/HTML) | 같은 데이터로 인쇄용 보고서·자동 EDA |

**두 길의 숫자는 같아야 한다.** `scripts/parity_check.py`가 같은 CSV로 KPI를 양쪽에서
계산해 비교하고, 1% 넘게 어긋나면 실패한다. 배포 전 필수.

## 절차 A — 새 CSV 분석

1. CSV를 연다. 인코딩(UTF-8/CP949/EUC-KR)과 기간 표기(`2023-01-01`/`202301`/`2023-01`)를 확인한다.
2. 화면: 파일을 끌어다 놓는다. 실패하면 `#fileChipText`와 브라우저 콘솔을 본다.
3. 파이프라인: `python analyze.py 파일.csv --out out`
4. `out/analysis_report.html`의 KPI 3개(최신월 전국·MoM·YoY)를 화면과 눈으로 맞춘다.
5. 공식 수치와 다르면 `data/README`가 아니라 원본 정의를 확인한다(합계행 포함 여부, 신규/누계).

## 절차 B — 지표·탭 추가

1. 화면: `Agg`(집계) → `Charts`(그리기) → 탭 HTML → `switchTab` 순서로 붙인다.
2. 파이프라인: 같은 계산을 `analyze.py`의 `duckdb_analysis`/`build_figures`에도 넣는다.
   **한쪽만 넣으면 parity가 깨진다.**
3. `python scripts/parity_check.py` → PASS, `python scripts/e2e_check.py` → 22/22.
4. `bash scripts/audit_local.sh` → design-17 100.0 A+ 유지(새 요소의 44px·대비 확인).

## 절차 C — 다른 주택 통계로 확장

1. `analyze.py`의 `COL_CANDS`(컬럼 자동 매핑)에 새 컬럼 이름을 추가한다.
2. `REGION_NORM`·`SIDO17`에 새 행정구역 명칭이 있으면 보강한다(예: 특별자치도 개편).
3. 지표 이름은 `index.html`의 라벨만 바꾸지 말고 `analyze.py`의 보고서 문구도 함께 바꾼다.

## 절차 D — 배포

1. `python scripts/make_og.py` → `og.png` 갱신.
2. 정적 파일만 올린다(Pages `/` 또는 Vercel prebuilt). `vendor/`(약 5MB)를 반드시 포함한다.
3. 라이브 감사: `python /workspace/scripts/design_17_audit.py <URL> --out-dir reports/live --fail-on-gate`
4. 라이브 화면에서 CSV를 한 번 올려 KPI가 보이는지 확인한다(정적 배포는 서버가 없다).

## 하지 말 것

- CDN 링크 다시 넣기(망분리·오프라인에서 화면이 죽는다)
- 화면에서만 계산식을 고치기(보고서와 숫자가 갈라진다)
- 실데이터 KPI를 합성 샘플 문구와 섞기 — `meta.is_sample` 표시를 유지한다
- `vendor/` 파일 손으로 수정하기(버전·해시가 사라진다)
