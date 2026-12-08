#!/usr/bin/env python3
"""디자인 시스템 패치 — 본문 16px, 랜딩 타이포, 푸터, 터치·넘침·대비 (한 번만 실행)."""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
p = ROOT / "index.html"
s = p.read_text(encoding="utf-8")

def rep(old: str, new: str) -> None:
    global s
    assert old in s, old[:60]
    s = s.replace(old, new, 1)

# 토큰: 대비 4.5:1 확보 (8A94A8 → 5B6779)
rep("--ink-faint:#8A94A8;", "--ink-faint:#5B6779;")
rep("font-size:14px;", "font-size:16px;")

# 상단 브랜드: h1 → .brand-title
rep(".topbar .brand h1{font-size:1.02rem;font-weight:700;margin:0;letter-spacing:-.02em;white-space:nowrap}",
    ".topbar .brand .brand-title{font-size:1.02rem;font-weight:700;letter-spacing:-.02em;white-space:nowrap}")

# 랜딩 타이포 위계
rep(".landing-head h2{font-weight:700;font-size:1.9rem;letter-spacing:-.03em;line-height:1.25}",
    """.landing-head h1{font-weight:700;font-size:clamp(2rem,4.2vw,2.9rem);letter-spacing:-.035em;line-height:1.2;margin:.2rem 0 .9rem;word-break:keep-all}
.landing-head h1 .accent{color:var(--risk)}
.landing-head .lede{font-size:1.02rem;line-height:1.75;color:var(--ink-soft);max-width:620px}""")
rep(".landing-head p{color:var(--ink-soft);max-width:560px}",
    ".landing-head p{color:var(--ink-soft);max-width:620px;font-size:1rem}")
rep(".landing-spec .spec b{display:block;color:var(--ink);font-size:.82rem;margin-bottom:.15rem}",
    """.landing-spec .spec h3{color:var(--ink);font-size:.95rem;font-weight:700;margin:0 0 .2rem;letter-spacing:-.01em}
.landing-spec .spec p{margin:0;font-size:.9rem;color:var(--ink-soft);line-height:1.6}
.landing-sub{font-size:1.15rem;font-weight:700;letter-spacing:-.02em;margin:2rem 0 .7rem}
.landing-note{margin-top:1.4rem;padding:.85rem 1rem;border:1px solid var(--line);border-left:3px solid var(--accent);
  border-radius:0 10px 10px 0;background:#FBFCFE}
.landing-note p{margin:0;font-size:.9rem;color:var(--ink-soft);line-height:1.7}
.landing-note b{color:var(--ink)}""")

# 푸터
rep(".tab-pane{display:none}",
    """.site-foot{margin-top:2rem;border-top:1px solid var(--line);background:#FBFCFE}
.foot-in{max-width:1180px;margin:0 auto;padding:1.6rem 1.25rem 2rem;display:grid;
  grid-template-columns:minmax(0,1fr) auto;gap:1.2rem 2rem;align-items:start}
.foot-brand{display:flex;gap:.6rem;align-items:flex-start}
.foot-brand .seal{display:grid;place-items:center;width:30px;height:30px;border-radius:50%;
  background:var(--ink);color:#fff;font-weight:700;font-size:.85rem;flex:none}
.foot-brand p{margin:0;font-size:.9rem;color:var(--ink-soft);line-height:1.6}
.foot-brand b{color:var(--ink)}
.foot-nav{display:flex;flex-wrap:wrap;gap:.1rem .9rem;align-content:start}
.foot-nav a{display:inline-flex;align-items:center;min-height:44px;min-width:44px;color:var(--ink-soft);
  text-decoration:none;font-size:.9rem}
.foot-nav a:hover{color:var(--accent);text-decoration:underline;text-underline-offset:3px}
.foot-meta{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:.3rem 1.4rem;border-top:1px solid var(--line);padding-top:.9rem}
.foot-meta p{margin:0;font-size:.8rem;color:var(--ink-faint);font-family:var(--font-mono)}
@media (max-width:760px){.foot-in{grid-template-columns:minmax(0,1fr)}}

.tab-pane{display:none}""")

# 인쇄 리포트 안의 옛 회색도 함께
s = s.replace(" .meta{color:#8A94A8;", " .meta{color:#5B6779;")

# 모바일: 터치 44px · 탭 가로 스크롤 (스타일 블록 끝)
rep("@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}",
    """@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
@media (max-width:900px){
  .topbar{position:static;flex-wrap:wrap;gap:.5rem;padding:.55rem .9rem}
  .topbar .file-chip{max-width:100%}
  .nav-analysis{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin;padding-bottom:.2rem}
  .nav-analysis .nav-link{min-height:44px;display:inline-flex;align-items:center;white-space:nowrap}
  .btn, .btn-sm, .form-select, .form-control, .dropdown-item, .region-checks label,
  .q-card, .landing-spec .spec, .foot-nav a, .dz-title, #dropzone { min-height:44px; }
  .btn-sm{min-width:44px}
  .filter-panel{position:static;max-height:none}
  .workbench{grid-template-columns:minmax(0,1fr)}
  .chart-grid{grid-template-columns:minmax(0,1fr)}
  .q-grid{grid-template-columns:minmax(0,1fr)}
  .kpi-strip{grid-template-columns:repeat(2,minmax(0,1fr))}
  .landing-spec{grid-template-columns:minmax(0,1fr)}
  #landing{margin:2.5vh auto}
}
@media (max-width:520px){
  .kpi-strip{grid-template-columns:minmax(0,1fr)}
}""")

p.write_text(s, encoding="utf-8")
print("design patch done", p.stat().st_size // 1024, "KB")
