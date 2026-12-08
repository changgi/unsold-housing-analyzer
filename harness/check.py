#!/usr/bin/env python3
"""출시 전 점검 H1~H7 — 미분양 주택현황 분석 스튜디오.

  H1 파일·발행 메타   H2 외부 의존·비밀값   H3 샘플·스키마
  H4 단위 테스트      H5 화면 실조작       H6 디자인 감사   H7 화면↔보고서 대조

빠른 점검(기본): H1~H4
전체: --with-e2e --with-parity --with-audit

사용법: python harness/check.py [--with-e2e] [--with-parity] [--with-audit]
"""
from __future__ import annotations

import glob
import json
import os
import pathlib
import re
import struct
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PB: list[tuple[str, str, bool, str]] = []


def ok(key, name, detail=""):
    PB.append((key, name, True, detail))
    print(f"  ✓ {key} {name}" + (f" — {detail}" if detail else ""))


def bad(key, name, detail=""):
    PB.append((key, name, False, detail))
    print(f"  ✗ {key} {name}" + (f" — {detail}" if detail else ""))


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" else None


def h1():
    need = ["index.html", "og.png", "robots.txt", "sitemap.xml", "manifest.webmanifest",
            "analyze.py", "requirements.txt", "Dockerfile", "README.md", "LICENSE",
            "assets/favicon.svg", "assets/apple-touch-icon.png",
            "vendor/plotly.min.js", "vendor/bootstrap.min.css", "vendor/xlsx.full.min.js",
            "vendor/papaparse.min.js", "vendor/fa/all.min.css",
            "vendor/skorea_provinces_geo_simple.json",
            "scripts/e2e_check.py", "scripts/parity_check.py", "skill/SKILL.md"]
    missing = [f for f in need if not (ROOT / f).exists()]
    if missing:
        bad("H1", "필수 파일", ",".join(missing))
    else:
        ok("H1", "필수 파일", f"{len(need)}개")

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    meta = ['property="og:image"', 'property="og:image:width"', 'property="og:image:height"',
            'rel="canonical"', 'property="og:url"', 'rel="apple-touch-icon"', 'rel="icon"',
            'name="viewport"', 'name="theme-color"']
    miss = [m for m in meta if m not in html]
    bad("H1", "발행 메타", ",".join(miss)) if miss else ok("H1", "발행 메타", "og·canonical·아이콘·viewport")

    size = png_size(ROOT / "og.png")
    ok("H1", "공유 카드", f"{size[0]}×{size[1]}") if size == (1200, 630) else bad("H1", "공유 카드", str(size))

    body_html = re.sub(r"<script[\s\S]*?</script>", "", html)
    h1s = len(re.findall(r"<h1[\s>]", body_html))
    ok("H1", "h1 하나", f"{h1s}개") if h1s == 1 else bad("H1", "h1 하나", f"{h1s}개")


def h2():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    py = (ROOT / "analyze.py").read_text(encoding="utf-8")
    text = html + py
    head = html.split("<script", 1)[0]
    ext = re.findall(r'(?:src|href)="(https?://[^"]+)"', head)
    allowed = ("https://changgi.archives.ai.kr/hub/hub-nav.js",)
    ext = [u for u in ext if u not in allowed and not u.startswith("https://github.com/")
           and not u.startswith("https://changgi.github.io/")]
    if ext:
        bad("H2", "머리 외부 의존", ",".join(ext[:3]))
    else:
        ok("H2", "머리 외부 의존", "0 (라이브러리 전부 vendor/)")

    # 실행 중 대체 경로(CDN 폴백·DuckDB-WASM)는 개수만 기록한다
    fallbacks = len(re.findall(r"https://(?:cdn|raw)\.", html))
    ok("H2", "대체 경로", f"{fallbacks}곳 (1순위는 로컬)")

    patterns = {
        "인증키(32자 hex)": r"\b[0-9a-f]{32}\b",
        "API 키 변수": r"(?i)(api[_-]?key|service[_-]?key)\s*[:=]\s*['\"][^'\"]{8,}",
        "토큰": r"\b(gh[pousr]_|xox[abprs]-|sk-[A-Za-z0-9]{20,})",
        "이메일": r"\b[\w.+-]+@[\w-]+\.(?:com|net|org|kr|io|co|edu|gov)\b",
    }
    hits = []
    for path in ROOT.rglob("*"):
        if path.is_dir() or path.suffix.lower() not in {".py", ".html", ".js", ".md", ".txt", ".json", ".yml", ".sh"}:
            continue
        if any(p in {"vendor", "reports", "snapshots", ".git", "__pycache__", ".pytest_cache", "data"} for p in path.parts):
            continue
        body = path.read_text(encoding="utf-8", errors="ignore")
        for label, rx in patterns.items():
            for m in re.finditer(rx, body):
                if label == "이메일" and ("changgi" in m.group(0) or "example" in m.group(0)):
                    continue
                hits.append(f"{label}:{path.name}")
    if hits:
        bad("H2", "비밀값·개인정보", ",".join(sorted(set(hits))[:4]))
    else:
        ok("H2", "비밀값·개인정보", "0건")


def h3():
    csv_path = ROOT / "data" / "sample_unsold_housing.csv"
    if not csv_path.exists():
        bad("H3", "합성 샘플", "data/sample_unsold_housing.csv 없음")
        return
    with open(csv_path, encoding="utf-8-sig") as fh:
        head = fh.readline().strip()
        rows = sum(1 for _ in fh)
    ok("H3", "합성 샘플", f"{rows:,}행 · {head}") if head == "지역,세부지역,기간,값" and rows > 1000 \
        else bad("H3", "합성 샘플", f"{rows}행 · {head}")

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    tabs = len(re.findall(r'data-tab="([a-z]+)"', html))
    ok("H3", "분석 탭", f"{tabs}개") if tabs == 10 else bad("H3", "분석 탭", str(tabs))


def h4():
    proc = subprocess.run([sys.executable, "-m", "pytest"], cwd=ROOT, capture_output=True, text=True, timeout=900)
    m = re.search(r"(\d+) passed", proc.stdout)
    if proc.returncode == 0 and m:
        ok("H4", "단위 테스트", f"{m.group(1)} passed")
    else:
        bad("H4", "단위 테스트", " ".join(proc.stdout.strip().splitlines()[-3:])[:160])


def h5():
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "e2e_check.py")],
                          cwd=ROOT, capture_output=True, text=True, timeout=900)
    m = re.search(r"(\d+)/(\d+) 통과", proc.stdout)
    ok("H5", "화면 실조작", m.group(0)) if proc.returncode == 0 and m else \
        bad("H5", "화면 실조작", (m.group(0) if m else proc.stderr[-160:]))


def h6():
    files = sorted(glob.glob(str(ROOT / "reports" / "d17" / "*.json")))
    if not files:
        bad("H6", "디자인 감사", "리포트 없음")
        return
    latest = max(files, key=os.path.getmtime)
    doc = json.loads(pathlib.Path(latest).read_text(encoding="utf-8"))
    site = doc["sites"][0]
    score, gate = site["score"]["total"], site.get("gate", {})
    ok("H6", "디자인 감사", f"{score} {site['score']['grade']} · 게이트 OK") if score >= 97 and gate.get("ok") \
        else bad("H6", "디자인 감사", f"{score} · 게이트 실패")


def h7():
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "parity_check.py")],
                          cwd=ROOT, capture_output=True, text=True, timeout=900)
    last = (proc.stdout.strip().splitlines() or [""])[-1]
    ok("H7", "화면↔보고서 숫자", last) if proc.returncode == 0 else bad("H7", "화면↔보고서 숫자", last or proc.stderr[-160:])


def main() -> int:
    args = set(sys.argv[1:])
    print("미분양 주택현황 분석 스튜디오 — 출시 전 점검")
    h1(); h2(); h3(); h4()
    if "--with-e2e" in args:
        h5()
    if "--with-parity" in args:
        h7()
    if "--with-audit" in args:
        h6()
    passed = sum(1 for _, _, good, _ in PB if good)
    print(f"\n{passed}/{len(PB)} 통과")
    return 0 if passed == len(PB) else 1


if __name__ == "__main__":
    raise SystemExit(main())
