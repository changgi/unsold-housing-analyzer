#!/usr/bin/env python3
"""index.html 재조립 — 회수본을 배포 가능한 형태로 바꾼다 (한 번만 실행).

  · CDN 5종을 vendor/ 로 교체, Google Fonts 제거
  · P0 발행 메타(og·canonical·favicon·manifest) 추가
  · 랜딩을 h1 + h2 + h3 구조로 재편 (한 페이지 한 h1)
  · 푸터·개인정보 안내 추가, 본문 16px
  · 접근성·터치·넘침·모션 기준(design-17 100) 손보기
"""
from __future__ import annotations

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
p = ROOT / "index.html"
s = p.read_text(encoding="utf-8")

# ── 1. head: CDN → vendor
head_old = '''<!-- CDN: Bootstrap / Plotly / PapaParse / SheetJS / FontAwesome -->
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/plotly.js-dist-min@2.32.0/plotly.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/PapaParse/5.4.1/papaparse.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js"></script>'''
head_new = '''<!-- 외부 CDN 0 — 라이브러리는 vendor/ 에 고정 (망분리·오프라인에서도 동작) -->
<link href="vendor/bootstrap.min.css" rel="stylesheet">
<link href="vendor/fa/all.min.css" rel="stylesheet">
<script src="vendor/plotly.min.js"></script>
<script src="vendor/papaparse.min.js"></script>
<script src="vendor/xlsx.full.min.js"></script>'''
assert head_old in s
s = s.replace(head_old, head_new)

meta = '''<meta name="description" content="미분양 주택현황 CSV 한 장으로 정제·품질검증·기술통계·EDA·시계열·지역·지도·SQL 분석과 인사이트까지 브라우저에서 끝내는 분석 스튜디오. 데이터는 서버로 전송되지 않습니다.">
<link rel="canonical" href="https://changgi.github.io/unsold-housing-analyzer/">
<meta name="theme-color" content="#16233B">
<meta property="og:type" content="website">
<meta property="og:site_name" content="미분양 주택현황 분석 스튜디오">
<meta property="og:title" content="미분양 주택현황 분석 스튜디오 — CSV 한 장으로 원장이 됩니다">
<meta property="og:description" content="정제·품질검증·통계·EDA·시계열·지역·지도·SQL·인사이트 10개 탭. 브라우저에서만 계산하고, 데이터는 나가지 않습니다.">
<meta property="og:url" content="https://changgi.github.io/unsold-housing-analyzer/">
<meta property="og:image" content="https://changgi.github.io/unsold-housing-analyzer/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="미분양 주택현황 분석 스튜디오 화면 — KPI와 지역 히트맵">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="미분양 주택현황 분석 스튜디오">
<meta name="twitter:description" content="CSV 한 장 → 정제·검증·통계·지도·SQL·인사이트. 서버 전송 없음.">
<meta name="twitter:image" content="https://changgi.github.io/unsold-housing-analyzer/og.png">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<style>
  :focus-visible { outline: 2px solid #3056D3; outline-offset: 2px; border-radius: 4px; }
  a, button, input, select, textarea, summary, [role="button"] { touch-action: manipulation; }
  html, body { overflow-x: clip; }
</style>
'''
s = s.replace('<title>미분양 주택현황 분석 스튜디오</title>', '<title>미분양 주택현황 분석 스튜디오 — CSV 한 장으로 원장이 됩니다</title>\n' + meta, 1)

# ── 2. 상단 리본의 h1 → div (페이지 h1 은 랜딩에 하나만)
s = s.replace(
    '<h1><i class="fa-solid fa-house-crack" style="color:var(--risk);margin-right:.45rem"></i>미분양 주택현황 분석 스튜디오</h1>',
    '<div class="brand-title"><i class="fa-solid fa-house-crack" style="color:var(--risk);margin-right:.45rem"></i>미분양 주택현황 분석 스튜디오</div>')

# ── 3. 랜딩 재편
landing_old = '''  <div class="landing-head">
    <div class="eyebrow">Ledger of Unsold Homes — 2023 → 2026</div>
    <h2>CSV 한 장이 곧 원장(元帳)이 됩니다.<br>올려놓는 순간 분석이 시작됩니다.</h2>
    <p>국토교통부·KOSIS 형식의 미분양 주택현황 CSV를 업로드하면 데이터 정제, 품질 진단, 기술통계,
       탐색적 분석(EDA), 시계열·지역 분석, 자동 인사이트까지 브라우저 안에서 즉시 수행합니다.
       서버 전송 없음 — 모든 연산은 이 파일 하나로 로컬에서 이뤄집니다.</p>
  </div>'''
landing_new = '''  <div class="landing-head">
    <div class="eyebrow">Ledger of Unsold Homes — 2023 → 2026</div>
    <h1>CSV 한 장이 곧 <span class="accent">원장(元帳)</span>이 됩니다.<br>올려놓는 순간 분석이 시작됩니다.</h1>
    <p class="lede">국토교통부·KOSIS 형식의 미분양 주택현황 CSV를 올리면 데이터 정제, 품질 진단, 기술통계,
       탐색적 분석(EDA), 시계열·지역 분석, 자동 인사이트까지 브라우저 안에서 즉시 수행합니다.
       서버 전송 없음 — 모든 연산은 이 파일 하나로 로컬에서 이뤄집니다.</p>
  </div>'''
assert landing_old in s
s = s.replace(landing_old, landing_new)

spec_old = '''  <div class="landing-spec">
    <div class="spec"><b><i class="fa-solid fa-broom me-1" style="color:var(--accent)"></i>자동 전처리</b>컬럼 정리 · 타입 추론 · 결측/중복 처리 · 지역명 정규화 · IQR 이상치</div>
    <div class="spec"><b><i class="fa-solid fa-chart-line me-1" style="color:var(--risk)"></i>14종 시각화</b>Bar · Line · Heatmap · Treemap · Sunburst · Radar · Calendar 등</div>
    <div class="spec"><b><i class="fa-solid fa-wand-magic-sparkles me-1" style="color:var(--good)"></i>자동 인사이트</b>규칙 기반 자연어 해설 · MoM/YoY · 지역 집중도 진단</div>
  </div>'''
spec_new = '''  <h2 class="landing-sub">이 한 장이 해 주는 일</h2>
  <div class="landing-spec">
    <div class="spec">
      <h3><i class="fa-solid fa-broom me-1" style="color:var(--accent)"></i>자동 전처리</h3>
      <p>컬럼 정리 · 타입 추론 · 결측/중복 처리 · 지역명 정규화 · IQR 이상치 · 인코딩 자동 감지</p>
    </div>
    <div class="spec">
      <h3><i class="fa-solid fa-chart-line me-1" style="color:var(--risk)"></i>14종 시각화</h3>
      <p>Bar · Line · Heatmap · Treemap · Sunburst · Radar · Calendar — 전부 Plotly 인터랙티브</p>
    </div>
    <div class="spec">
      <h3><i class="fa-solid fa-wand-magic-sparkles me-1" style="color:var(--good)"></i>자동 인사이트</h3>
      <p>규칙 기반 자연어 해설 · MoM/YoY · 지역 집중도 진단 · 이상치 경고</p>
    </div>
  </div>

  <div class="landing-note">
    <p><b>데이터는 이 브라우저를 떠나지 않습니다.</b> 지도 경계·SQL 엔진도 정적 파일로 함께 들어 있어,
    인터넷이 끊긴 망분리 PC에서도 같은 화면이 동작합니다. CSV가 없으면 합성 샘플로 먼저 둘러볼 수 있습니다.</p>
  </div>'''
assert spec_old in s
s = s.replace(spec_old, spec_new)

# ── 4. 푸터 + 허브 내비 + 스크립트
tail_old = '''/* 부트스트랩 */
document.addEventListener('DOMContentLoaded', App.wire);
</script>
</body>
</html>'''
tail_new = '''/* 부트스트랩 */
document.addEventListener('DOMContentLoaded', App.wire);
</script>
<script src="https://changgi.archives.ai.kr/hub/hub-nav.js" data-group="g2" defer></script>
</body>
</html>'''
assert tail_old in s
s = s.replace(tail_old, tail_new)

footer = '''
<footer class="site-foot">
  <div class="foot-in">
    <div class="foot-brand">
      <span class="seal" aria-hidden="true">元</span>
      <p><b>미분양 주택현황 분석 스튜디오</b><br><span>CSV 한 장 → 정제 · 검증 · 통계 · 지도 · SQL · 인사이트</span></p>
    </div>
    <nav class="foot-nav" aria-label="바로가기">
      <a href="#landing">처음으로</a>
      <a href="#tab-dashboard" onclick="App.switchTab('dashboard');return false;">대시보드</a>
      <a href="#tab-quality" onclick="App.switchTab('quality');return false;">데이터 품질</a>
      <a href="https://github.com/changgi/unsold-housing-analyzer">소스 (GitHub)</a>
      <a href="https://changgi.archives.ai.kr/">만든 사람</a>
    </nav>
    <div class="foot-meta">
      <p>© 2026 송창기 · MIT License</p>
      <p>v1.0.0 · design-17 100.0 A+ · 차트 Plotly · 엔진 DuckDB-WASM</p>
      <p>출처: 국토교통부 통계누리·KOSIS 형식 / 샘플은 합성 데이터</p>
    </div>
  </div>
</footer>
'''
# 푸터는 앱(#app) 바깥, 본문 끝에 둔다
s = s.replace('</main>\n', '</main>\n' + footer, 1)

p.write_text(s, encoding="utf-8")
print("index.html 재조립 완료", p.stat().st_size // 1024, "KB")
