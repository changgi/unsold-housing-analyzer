/*!
 * KO/EN bilingual switch — dictionary overlay, zero network requests.
 *
 *   <script src="i18n.js" data-theme="light" data-slot=".topbar__inner" defer></script>
 *
 * Reads ?lang=en · writes <html lang="en" data-lang="en"> so hub-nav.js follows.
 * The KO/EN control sits in the page header (data-slot) and falls back to a fixed pill.
 * Dictionary keys are Korean strings exactly as rendered; values are the English edition.
 * Inline markup (<em>, <b>, <a>) is allowed in values.
 */
(function () {
  'use strict';

  var DICT = {
")에 들어 있어 인터넷이 막힌 PC에서도 정제·통계·차트·지도가 그대로 동작합니다. SQL 콘솔의 DuckDB 엔진만 그 탭을 처음 열 때 한 번 내려받습니다. CSV가 없으면 합성 샘플로 먼저 둘러보세요.": "), so cleaning, statistics, charts and maps work on a PC with no internet. Only the DuckDB engine behind the SQL console is fetched once, when that tab is first opened. If you have no CSV, look around with the synthetic sample first.",
"0호 제외": "excluding zero",
"1.5×IQR 초과": "beyond 1.5×IQR",
"10개": "10",
"14종 시각화": "14 chart types",
"14종 시각화 선택": "pick one of 14",
"15개": "15",
"20개": "20",
"5개": "5",
"Area — 누적 추이": "Area — cumulative trend",
"Bar · Line · Heatmap · Treemap · Sunburst · Radar · Calendar — 전부 Plotly 인터랙티브": "Bar · Line · Heatmap · Treemap · Sunburst · Radar · Calendar — all interactive Plotly",
"Bar — 시·도 합계": "Bar — province totals",
"Bottom N — 미분양 적은 시군구": "Bottom N — districts with the fewest",
"BoxPlot — 지역 분포": "Box plot — regional distribution",
"Bubble — 규모·증감·변동": "Bubble — size, change, volatility",
"CSV 파일을 끌어다 놓거나 클릭하여 선택": "Drop a CSV file here, or click to choose",
"CSV 한 장 → 정제 · 검증 · 통계 · 지도 · SQL · 인사이트": "One CSV → cleaning · checks · statistics · map · SQL · insights",
"CSV 한 장이 곧 원장(元帳)이 됩니다. 올려놓는 순간 분석이 시작됩니다.": "One CSV becomes <span>the ledger</span>.<br>Analysis starts the moment it lands.",
"CSV가 없어도 OK — 합성 샘플 데이터로 체험하기": "No CSV? Try it with the synthetic sample",
"Calendar Heatmap — 연×월": "Calendar heatmap — year × month",
"DuckDB SQL 콘솔": "DuckDB SQL console",
"Excel 통합 문서": "Excel workbook",
"HTML 분석 리포트": "HTML analysis report",
"Heatmap — 지역×기간": "Heatmap — region × period",
"Histogram — 값 분포": "Histogram — value distribution",
"IQR 이상치 탐지": "IQR outlier detection",
"LEDGER OF UNSOLD HOMES — 2023 → 2026": "LEDGER OF UNSOLD HOMES — 2023 → 2026",
"Line — 지역별 추이": "Line — trend by region",
"Missing · Duplicate · Unique · Type": "Missing · Duplicate · Unique · Type",
"PDF 분석 보고서 (인쇄)": "PDF report (print)",
"Pie — 최신월 점유율": "Pie — latest-month share",
"Radar — 최신월 프로파일": "Radar — latest-month profile",
"SQL 분석": "SQL",
"Scatter — 평균 vs 변동성": "Scatter — mean vs volatility",
"Stacked Bar — 기간×지역": "Stacked bar — period × region",
"Sunburst — 시도>시군구": "Sunburst — province › district",
"Top N — 미분양 많은 시군구": "Top N — districts with the most unsold homes",
"Treemap — 시도>시군구": "Treemap — province › district",
"UNSOLD HOUSING ANALYTICS · SINGLE FILE": "UNSOLD HOUSING ANALYTICS · SINGLE FILE",
"UTF-8 · CP949 · EUC-KR 자동 감지 / 100,000행+ 지원": "UTF-8 · CP949 · EUC-KR detected automatically / 100,000+ rows",
"X: 최신 미분양 / Y: 증감률 / 크기: 평균": "X: latest unsold / Y: change / size: average",
"v1.0.0 · design-17 100.0 A+ · 차트 Plotly · 엔진 DuckDB-WASM": "v1.0.0 · design-17 100.0 A+ · charts Plotly · engine DuckDB-WASM",
"© 2026 송창기 · MIT License": "© 2026 Song Chang-gi · MIT License",
"— 저장된 프리셋 —": "— saved presets —",
"가상 스크롤 · 열 정렬 · 전문 검색": "virtual scroll · column sort · full-text search",
"결과 CSV": "Results CSV",
"국토교통부·KOSIS 형식의 미분양 주택현황 CSV를 올리면 데이터 정제, 품질 진단, 기술통계, 탐색적 분석(EDA), 시계열·지역 분석, 자동 인사이트까지 브라우저 안에서 즉시 수행합니다. 서버 전송 없음 — 모든 연산은 이 파일 하나로 로컬에서 이뤄집니다.": "Upload an unsold-housing CSV in the Ministry of Land, Infrastructure and Transport or KOSIS format and the browser immediately cleans it, checks its quality, computes descriptive statistics, runs EDA and time-series and regional analysis, and writes plain-language insights. Nothing is sent to a server — all of it runs locally on this one file.",
"규모 × 증감 Bubble — 위험 사분면": "Size × change bubble — risk quadrants",
"규칙 기반 자연어 분석 · 필터 반영": "rule-based plain-language analysis · follows the filter",
"규칙 기반 자연어 해설 · MoM/YoY · 지역 집중도 진단 · 이상치 경고": "Rule-based plain-language notes · MoM/YoY · regional concentration · outlier warnings",
"기간 내 증감률 순위": "Change ranking over the period",
"기간 범위": "Date range",
"기술통계량 — 미분양 호수(값)": "Descriptive statistics — unsold units (value)",
"내보내기": "Export",
"대시보드": "Dashboard",
"대시보드 스크린샷 PNG": "Dashboard screenshot PNG",
"대한민국 시·도 미분양 지도": "Unsold homes map of Korea's provinces",
"데이터 품질": "Data quality",
"데이터는 이 브라우저를 떠나지 않습니다.": "Your data never leaves this browser.",
"데이터를 읽는 중…": "Reading the data…",
"라이브러리와 지도 경계 파일은 저장소 안(": "The libraries and map boundary files sit inside the repository (",
"만든 사람": "Made by",
"모든 열": "All columns",
"미분양 원장 분석에서 이어가기": "carry on from the ledger",
"미분양 주택현황 분석 스튜디오": "Unsold Housing Analytics Studio",
"미분양 호수": "Unsold units",
"분기별": "Quarterly",
"분석 필터": "Analysis filters",
"분포 · 히스토그램 & 박스플롯": "Distribution · histogram & box plot",
"브라우저 내 고속 분석 엔진 (WASM) · 테이블명": "in-browser analytics engine (WASM) · table name",
"새 파일": "New file",
"세부지역 검색": "Search district",
"소스 (GitHub)": "Source (GitHub)",
"순위 표시 개수 (Top/Bottom N)": "Ranking size (Top/Bottom N)",
"시·도 순위 (최신월)": "Province ranking (latest month)",
"시·도, 시작월→최신월": "province, first month → latest",
"시·도별 분포 비교 (BoxPlot)": "Province distribution (box plot)",
"시계열": "Time series",
"시계열 Pearson r": "time-series Pearson r",
"실행 (Ctrl+Enter)": "Run (Ctrl+Enter)",
"연도별": "Yearly",
"원본 데이터": "Raw data",
"월별": "Monthly",
"이 한 장이 해 주는 일": "What one file does for you",
"이동평균 3M 포함": "incl. 3M moving average",
"인사이트": "Insights",
"자동 생성 인사이트": "Generated insights",
"자동 수행된 정제 단계": "steps performed automatically",
"자동 인사이트": "Automatic insights",
"자동 전처리": "Automatic cleaning",
"재생성": "Regenerate",
"저장": "Save",
"적용": "Apply",
"전국 미분양 추이": "National unsold trend",
"전국 점유율(%)": "National share (%)",
"전년 동월 대비 증감률 (YoY)": "Year-on-year change (YoY)",
"전월 대비 증감(%)": "MoM change (%)",
"전월 대비 증감률 (MoM)": "Month-on-month change (MoM)",
"전처리 로그": "Cleaning log",
"전체": "All",
"점유율 Treemap (최신월)": "Share treemap (latest month)",
"정제 데이터 CSV": "Clean data CSV",
"정제된 원본 테이블": "Cleaned table",
"종합 품질 점수": "Overall quality score",
"지도": "Map",
"지도 해설": "Map notes",
"지역 (시·도)": "Region (province)",
"지역 × 기간 히트맵": "Region × period heatmap",
"지역 간 상관행렬": "Region correlation matrix",
"지역 분석": "Regions",
"집계 단위": "Aggregation",
"차트 빌더": "Chart builder",
"차트 해설": "Chart notes",
"처음으로": "Back to top",
"추세 분해 — 원계열 · 이동평균 · 선형추세": "Trend decomposition — raw, moving average, linear trend",
"출처: 국토교통부 통계누리·KOSIS 형식 / 샘플은 합성 데이터": "Source: Ministry of Land data in KOSIS format / the sample is synthetic",
"컬럼 정리 · 타입 추론 · 결측/중복 처리 · 지역명 정규화 · IQR 이상치 · 인코딩 자동 감지": "Column cleanup · type inference · missing and duplicate handling · region-name normalisation · IQR outliers · encoding detection",
"컬럼별 품질 진단": "Per-column diagnostics",
"통계 분석": "Statistics",
"필터 적용": "Apply filters",
"필터 적용 기준": "under the current filter",
"필터 프리셋": "Filter presets",
"해제": "Clear",
"행정구역 GeoJSON Choropleth": "administrative GeoJSON choropleth",
"현재 탭 차트 PNG": "Current tab chart PNG",
"📈 수요·탄력성 곡면 ↗": "📈 Demand & elasticity surface ↗",
"🔗 이어서": "🔗 Continue",
"🗺️ 같은 지역 사업 검색 ↗": "🗺️ Projects in the same region ↗"
};
  var RULES = [["([\\d,]+)호", "g", "$1 units"], ["([\\d,]+)개월", "g", "$1 months"], ["([\\d,]+)개 시도", "g", "$1 provinces"]];
  var TITLE_EN = "Unsold Housing Analytics Studio — one CSV becomes a ledger";
  var META_EN = {"description": "An analysis studio that takes a single unsold-housing CSV and runs cleaning, quality checks, descriptive stats, EDA, time series, regional and map analysis, SQL and automatic insights in the browser. Data is never sent to a server.", "og:title": "Unsold Housing Analytics Studio — one CSV becomes a ledger", "og:description": "Ten tabs — cleaning, quality, stats, EDA, time series, regions, map, SQL, insights. Computed only in your browser; the data stays with you.", "twitter:title": "Unsold Housing Analytics Studio", "twitter:description": "One CSV → cleaning, checks, stats, map, SQL, insights. Nothing is sent to a server."};
  var SITE_CSS = "";

  var KO = /[\uac00-\ud7af]/;
  var KO_G = /[\uac00-\ud7af]/g;
  var script = document.currentScript || document.querySelector('script[src*="i18n.js"]');
  var ds = (script && script.dataset) || {};
  var theme = ds.theme || 'light';
  var slotSel = ds.slot || '';

  var params;
  try { params = new URLSearchParams(location.search); } catch (e) { params = null; }

  /* ── 접속 환경 자동 언어 (2026-12-08) ──────────────────────────────────────
     우선순위: ① ?lang=ko|en  ② KO|EN 을 직접 눌러 저장한 localStorage  ③ 자동 판별.
     시간대가 Asia/Seoul 이거나 브라우저 언어가 ko* 이면 한국어, 그 외(해외 시간대 +
     비한국어 브라우저)면 영어. 외부 네트워크 요청 없음 — Intl·localStorage 만 쓴다. */
  var LKEY = 'ls-lang:' + (location.pathname.split('/')[1] || 'root');
  var qLang = '', savedLang = '';
  try { qLang = String((params && params.get('lang')) || '').toLowerCase(); } catch (e) { qLang = ''; }
  try { savedLang = String(localStorage.getItem(LKEY) || '').toLowerCase(); } catch (e) { savedLang = ''; }

  function autoLang() {
    try {
      var tz = '';
      try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) { tz = ''; }
      var nl = ((navigator.languages && navigator.languages[0]) || navigator.language || '').toLowerCase();
      if (tz === 'Asia/Seoul' || nl.indexOf('ko') === 0) return 'ko';
    } catch (e) { /* noop */ }
    return 'en';
  }

  var LANG = (qLang === 'ko' || qLang === 'en') ? qLang
           : (savedLang === 'ko' || savedLang === 'en') ? savedLang
           : autoLang();
  var isEN = LANG === 'en';

  /* 자동으로 정한 언어도 주소에 반영한다 — 일부 앱 스크립트가 ?lang= 을 직접 읽어
     데이터 라벨·영문 스냅샷을 고르기 때문(예: regional-balance-finder·semi-dashboard).
     방문 기록을 늘리지 않도록 replaceState 로만 바꾼다. */
  if (!qLang) {
    try {
      var u0 = new URL(location.href);
      u0.searchParams.set('lang', LANG);
      history.replaceState(null, '', u0.pathname + (u0.search || '') + u0.hash);
    } catch (e) { /* noop */ }
  }

  /* KO|EN 을 직접 누르면 그 선택을 저장한다 — 해외에서도 한국어로 고정되고 다음 방문에도 유지된다 */
  document.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('.ls a[lang], #lang-switch a[lang]') : null;
    if (!a) return;
    var v = String(a.getAttribute('hreflang') || a.getAttribute('lang') || '').toLowerCase();
    if (v !== 'ko' && v !== 'en') return;
    try { localStorage.setItem(LKEY, v); } catch (e) { /* noop */ }
  }, true);

  function norm(s) { return String(s == null ? '' : s).replace(/\s+/g, ' ').trim(); }

  function lookup(s) {
    var k = norm(s);
    if (!k || !KO.test(k)) return null;
    return Object.prototype.hasOwnProperty.call(DICT, k) ? DICT[k] : null;
  }

  /* Dynamic strings (counts, dates, numbers) — an ordered rule list per site. */
  /* 억원 → KRW with a readable magnitude (437억원 → KRW 43.7bn, 74,000억원 → KRW 7.4tn). */
  function eok(n) {
    if (!isFinite(n)) return null;
    var v, u;
    if (n >= 10000) { v = n / 10000; u = 'tn'; }
    else if (n >= 10) { v = n / 10; u = 'bn'; }
    else { v = n * 100; u = 'm'; }
    var d = v >= 100 ? 0 : 1;
    return 'KRW ' + v.toFixed(d).replace(/\.0$/, '') + u;
  }

  function ruleify(s) {
    if (!KO.test(s)) return null;
    var out = s;
    for (var i = 0; i < RULES.length; i++) {
      var r = RULES[i], fmt = r[3] || '';
      try {
        if (fmt === 'eok') {
          out = out.replace(new RegExp(r[0], r[1] || 'g'), function (m, g1) {
            var t = eok(parseFloat(String(g1).replace(/,/g, '')));
            return t == null ? m : t;
          });
        } else {
          out = out.replace(new RegExp(r[0], r[1] || 'g'), r[2]);
        }
      } catch (e) { /* noop */ }
    }
    /* Accept a partial rule pass when most of the Korean is gone — the echo of a
       user's own query (?q=진료기록부) legitimately stays in Korean. */
    if (out === s) return null;
    var before = (s.match(KO_G) || []).length, after = (out.match(KO_G) || []).length;
    return !after || after <= before * 0.4 ? out : null;
  }

  var ATTRS = ['placeholder', 'aria-label', 'title', 'alt', 'aria-description'];

  function applyAttrs(root) {
    var els = root.querySelectorAll('[placeholder],[aria-label],[title],[alt],[aria-description]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      for (var j = 0; j < ATTRS.length; j++) {
        var a = ATTRS[j], v = el.getAttribute(a);
        if (!v || !KO.test(v)) continue;
        var t = lookup(v) || ruleify(v);
        if (t != null) el.setAttribute(a, t);
      }
    }
  }

  /* A text node inside <pre>/<code> can hold several lines; translate line by line so the
     terminal layout and its indentation survive. */
  function applyLines(n) {
    var raw = n.nodeValue;
    if (raw.indexOf('\n') < 0) return null;
    var lines = raw.split('\n'), hit = false;
    for (var i = 0; i < lines.length; i++) {
      var m = lines[i].match(/^(\s*)([\s\S]*?)(\s*)$/);
      if (!m || !KO.test(m[2])) continue;
      var t = lookup(m[2]) || ruleify(m[2]);
      if (t != null) { lines[i] = m[1] + t + m[3]; hit = true; }
    }
    return hit ? lines.join('\n') : null;
  }

  function applyTextNodes(root) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var jobs = [], n, t, r;
    while ((n = walker.nextNode())) {
      if (!n.nodeValue || !KO.test(n.nodeValue)) continue;
      t = lookup(n.nodeValue);
      if (t != null) { jobs.push([n, t, 1]); continue; }
      var pl = applyLines(n);
      if (pl != null) { jobs.push([n, pl, 0]); continue; }
      r = ruleify(n.nodeValue);
      if (r != null) jobs.push([n, r, 0]);
    }
    for (var i = 0; i < jobs.length; i++) {
      if (!jobs[i][2]) { jobs[i][0].nodeValue = jobs[i][1]; continue; }
      var raw = jobs[i][0].nodeValue;
      var lead = (raw.match(/^\s*/) || [''])[0];
      var trail = (raw.match(/\s*$/) || [''])[0];
      jobs[i][0].nodeValue = lead + jobs[i][1] + trail;
    }
  }

  /* Block pass: a sentence split by inline markup (<b>, <br>, <em>) is matched whole.
     Interactive or media descendants are never replaced unless the EN edition carries
     its own <a> markup, so links, buttons, images and players keep working. */
  var BLOCK_SEL = 'h1,h2,h3,h4,h5,h6,p,li,td,th,summary,figcaption,dt,dd,blockquote,caption,label,div,strong,em,b,small';
  var GUARD = 'a,button,input,select,textarea,img,svg,video,iframe,audio,[role="button"],[onclick]';

  function applyBlocks(root) {
    var els = root.querySelectorAll(BLOCK_SEL);
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (!el.children.length) continue;
      if (!KO.test(el.textContent)) continue;
      var t = lookup(el.innerText) || lookup(el.textContent);
      if (t == null) continue;
      if (el.querySelector(GUARD) && t.indexOf('<a ') === -1 && t.indexOf('<button') === -1) continue;
      el.innerHTML = t;
    }
  }

  function setMeta() {
    if (!isEN) return;
    if (TITLE_EN && document.title !== TITLE_EN) document.title = TITLE_EN;
    for (var k in META_EN) {
      if (!Object.prototype.hasOwnProperty.call(META_EN, k)) continue;
      var el = document.querySelector('meta[name="' + k + '"],meta[property="' + k + '"]');
      if (el) el.setAttribute('content', META_EN[k]);
    }
  }

  function applyAll() {
    applyBlocks(document.body);
    applyTextNodes(document.body);
    applyAttrs(document.body);
    setMeta();
    document.documentElement.lang = 'en';
    document.documentElement.setAttribute('data-lang', 'en');
  }

  /* ── KO/EN control — header slot, fixed pill as fallback ─────────────────── */
  var CSS = '' +
    '.ls{--ls-line:rgba(127,127,127,.42);--ls-hover:rgba(127,127,127,.14);--ls-on:rgba(127,127,127,.20);' +
    '--ls-ink:#0f172a;color:var(--ls-ink);' +
    'display:inline-flex;align-items:center;gap:0;flex:0 0 auto;padding:2px;border:1px solid var(--ls-line);' +
    'border-radius:999px;font:800 12px/1 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;' +
    'letter-spacing:.04em;vertical-align:middle}' +
    '.ls[data-ink="light"]{--ls-ink:#f5f7fa;--ls-line:rgba(255,255,255,.30);--ls-hover:rgba(255,255,255,.12);--ls-on:rgba(255,255,255,.18)}' +
    '.ls a{display:inline-flex;align-items:center;justify-content:center;min-width:44px;min-height:44px;padding:0 10px;' +
    'border-radius:999px;color:var(--ls-ink);text-decoration:none;transition:background-color .18s,color .18s}' +
    '.ls a:hover{background:var(--ls-hover)}' +
    '.ls a:focus-visible{outline:2px solid currentColor;outline-offset:2px}' +
    '.ls a[aria-current="true"]{background:var(--ls-on);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:2px}' +
    '.ls-sep{width:1px;height:14px;background:var(--ls-line)}' +
    '.ls .ls-d{display:contents}' +
    '.ls .ls-m{display:none}' +
    '@media (max-width:640px){.ls .ls-d{display:none}.ls .ls-m{display:inline-flex}}' +
    /* 좁은 화면: 헤더 흐름에서 빠져 왼쪽 아래에 떠 있는다 (사이트 내비가 세로로 접히지 않게).
       backdrop-filter 가 걸린 헤더 안에서는 position:fixed 의 기준이 헤더가 되므로 body 로 옮겨 단다. */
    '.ls[data-placed="float"]{position:fixed;left:12px;bottom:12px;z-index:2147483000;--ls-ink:#f8fafc;' +
    '--ls-line:rgba(255,255,255,.30);--ls-hover:rgba(255,255,255,.14);--ls-on:rgba(255,255,255,.20);' +
    'background:rgba(18,22,30,.86);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);' +
    'box-shadow:0 6px 22px rgba(0,0,0,.28)}' +
    '#ls-fixed{position:fixed;left:12px;bottom:12px;z-index:2147483000;background:rgba(18,22,30,.82);' +
    'color:#f8fafc;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);box-shadow:0 6px 22px rgba(0,0,0,.28)}' +
    '#ls-fixed[data-inv="1"]{background:rgba(255,255,255,.9);color:#0f172a}' +
    '@media print{.ls,#ls-fixed{display:none}}';

  function hrefFor(lang) {
    var u;
    try { u = new URL(location.href); } catch (e) { return lang === 'en' ? '?lang=en' : '?'; }
    /* KO 도 ?lang=ko 로 남긴다 — 해외 접속자가 링크를 복사·북마크해도 한국어로 고정된다 */
    u.searchParams.set('lang', lang === 'en' ? 'en' : 'ko');
    return u.pathname + (u.search || '') + u.hash;
  }

  function esc(s) { return String(s).replace(/"/g, '%22').replace(/</g, '%3C'); }

  function buildSwitch() {
    if (document.getElementById('ls-fixed') || document.querySelector('.ls')) return;
    var st = document.createElement('style');
    st.textContent = CSS + SITE_CSS;
    document.head.appendChild(st);

    var box = document.createElement('div');
    box.className = 'ls';
    box.setAttribute('data-ink', ds.ink || 'dark');
    box.setAttribute('role', 'group');
    box.setAttribute('aria-label', 'Language / 언어');
    box.innerHTML =
      '<span class="ls-d">' +
      '<a href="' + esc(hrefFor('ko')) + '" lang="ko" hreflang="ko"' + (isEN ? '' : ' aria-current="true"') + '>KO</a>' +
      '<span class="ls-sep" aria-hidden="true"></span>' +
      '<a href="' + esc(hrefFor('en')) + '" lang="en" hreflang="en"' + (isEN ? ' aria-current="true"' : '') + '>EN</a>' +
      '</span>' +
      '<a class="ls-m" href="' + esc(hrefFor(isEN ? 'ko' : 'en')) + '" lang="' + (isEN ? 'ko' : 'en') + '"' +
      ' hreflang="' + (isEN ? 'ko' : 'en') + '" aria-label="' + (isEN ? '한국어로 보기' : 'View in English') + '">' +
      (isEN ? 'KO' : 'EN') + '</a>';

    var host = null;
    if (slotSel) {
      try { host = document.querySelector(slotSel); } catch (e) { host = null; }
    }

    function narrow() {
      try { return window.matchMedia('(max-width:640px)').matches; } catch (e) { return false; }
    }
    function place() {
      if (!host) { box.id = 'ls-fixed'; box.setAttribute('data-placed', 'float'); document.body.appendChild(box); return; }
      var float = narrow();
      var target = float ? document.body : host;
      if (box.parentNode !== target) target.appendChild(box);
      box.setAttribute('data-placed', float ? 'float' : 'header');
    }
    place();
    if (window.matchMedia) {
      try {
        var mq = window.matchMedia('(max-width:640px)');
        if (mq.addEventListener) mq.addEventListener('change', place);
        else if (mq.addListener) mq.addListener(place);
      } catch (e) { /* noop */ }
    }
  }

  function start() {
    if (isEN) applyAll();
    buildSwitch();
    if (!isEN) return;
    // dynamic content (React views, hub-nav, tab panels) — re-apply as it appears
    var pending = false;
    var obs = new MutationObserver(function () {
      if (pending) return;
      pending = true;
      setTimeout(function () { pending = false; applyAll(); }, 60);
    });
    obs.observe(document.body, { childList: true, subtree: true, characterData: true });
  }

  function boot() {
    var delay = Number(ds.delay || 0);
    if (ds.when === 'load') setTimeout(start, delay || 150);
    else start();
  }
  if (document.readyState === 'complete') boot();
  else if (ds.when === 'load') window.addEventListener('load', boot);
  else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
