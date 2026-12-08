# 변경 이력

## v1.0.0 — 2026-12-08 · 프로젝트화

2026-07-14 세션의 「미분양 주택현황 분석 툴」(단일 `index.html` 127KB + `analyze.py` 41KB)을
배포 가능한 프로젝트로 다시 세웠다.

### 추가
- `scripts/e2e_check.py` — Playwright 실조작 **22항목**(랜딩·샘플·업로드·10탭·지도·SQL·
  프리셋·스크린샷·인쇄 리포트·콘솔 0·390px 넘침 0)
- `scripts/parity_check.py` — **화면 KPI ↔ 파이프라인 계산 대조**(최신월·MoM·YoY·최다 시군구)
- `scripts/make_demo_sample.py` — 실제 통계의 모양을 닮은 시연용 합성 샘플(2,124행·17시도·36개월)
- `scripts/audit_local.sh` · `scripts/make_og.py` · `scripts/rebuild_page.py` · `scripts/patch_design.py`
- `harness/check.py` — H1 파일·메타 / H2 외부 의존·비밀값 / H3 샘플·탭 / H4 테스트 /
  H5 실조작 / H6 디자인 / H7 화면↔보고서
- `tests/` — pytest **17건**(적재·정규화·집계 정합·MoM 수동 검산·시각화·Excel/HTML/PDF·CLI 완주)
- `skill/SKILL.md` — 새 CSV·지표·탭을 붙이는 절차와 금지 사항
- P0 발행 메타(og 1200×630·canonical·favicon·apple-touch-icon·manifest·robots·sitemap)
- 푸터(링크 5·저작권·버전·출처), `hub/hub-nav.js` 연동

### 수정 (회수본 대비)
- **CDN 5종 → `vendor/` 고정**(Plotly·Bootstrap·PapaParse·SheetJS·Font Awesome·지도 경계).
  외부 요청 0으로 줄여 망분리 PC에서도 화면이 뜬다. (DuckDB-WASM만 SQL 탭 첫 진입 시 CDN)
- 지도 경계 GeoJSON을 로컬 파일 우선으로 바꿈(없으면 CDN 폴백).
- 페이지 h1이 상단 리본의 작은 제목(1.02rem)이었다 → 랜딩에 실제 h1, 리본은 `div`로.
- 본문 14px → **16px**, 보조 회색 `#8A94A8`(대비 2.6:1) → `#5B6779`(4.9:1),
  버튼 아웃라인·주홍 텍스트 대비 보정(전수 100% 통과).
- 390px에서 상단 리본 부제가 111px 넘치던 문제 → 모바일에서 숨김, 탭 바는 가로 스크롤.
- 모바일 터치 타겟 44px 일괄 보정(탭·버튼·셀렉트·드롭다운).
- `vendor/` 3종 최소 패치: Font Awesome `font-display:block → swap`,
  Bootstrap의 `:focus:not(:focus-visible){outline:0}` 계열 23곳에 `box-shadow:none` 보강
  (포커스 표시를 지우고 대체 표시를 두지 않던 규칙).
- 스크립트 4종 `defer` (렌더 차단 제거).
- Dockerfile이 `vendor/`·`assets/`를 복사하지 않아 화면이 깨지던 문제 → 포함.

### 검증
- design-17 **100.0 A+**(1920·390, P0 게이트 OK) · UI Craft strict **100.0 A+**
- pytest **17 passed** · 실조작 **22/22** · 화면↔보고서 **불일치 0**
- 콘솔 오류 0 · 가로 넘침 0px(랜딩·앱 화면)
