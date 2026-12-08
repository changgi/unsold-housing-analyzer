#!/usr/bin/env python3
"""라이브 사이트 실조작 점검 — 배포된 주소에서 샘플을 올려 KPI·탭·넘침을 확인한다.

사용법: python scripts/live_check.py
"""
from __future__ import annotations

import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
for cand in (pathlib.Path("/workspace/pwlibs"), pathlib.Path.home() / "pwlibs"):
    if cand.exists():
        os.environ["LD_LIBRARY_PATH"] = str(cand) + ":" + os.environ.get("LD_LIBRARY_PATH", "")

from playwright.sync_api import sync_playwright  # noqa: E402

URL = "https://changgi.github.io/unsold-housing-analyzer/"
SHOTS = ROOT / "snapshots"


def main() -> int:
    SHOTS.mkdir(exist_ok=True)
    errors: list[str] = []
    results: list[tuple[str, bool, str]] = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok), detail))
        print(("  ✓ " if ok else "  ✗ ") + name + (f" — {detail}" if detail else ""))

    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1920, "height": 1080})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(URL, wait_until="load")
        page.wait_for_timeout(900)
        check("라이브 랜딩", page.locator("h1").count() == 1 and page.is_visible("#dropzone"))

        page.click("text=합성 샘플 데이터로 체험하기")
        page.wait_for_selector("#kpiStrip .kpi", timeout=90000)
        page.wait_for_timeout(1200)
        kpi = page.locator("#kpiStrip .kpi").count()
        check("라이브 샘플 분석", kpi >= 4, f"KPI {kpi}개")

        for tab in ("quality", "map", "insights"):
            page.click(f'button[data-tab="{tab}"]')
            page.wait_for_timeout(1200)
            check(f"라이브 탭 · {tab}", page.locator(f"#tab-{tab}.active").count() == 1)

        page.click('button[data-tab="dashboard"]')
        page.wait_for_timeout(700)
        page.screenshot(path=str(SHOTS / "live-dashboard-1920.png"))

        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(700)
        overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        check("라이브 390px 넘침 0", overflow <= 1, f"{overflow}px")
        page.screenshot(path=str(SHOTS / "live-dashboard-390.png"))

        page.set_viewport_size({"width": 1920, "height": 1080})
        page.goto(URL, wait_until="load")
        page.wait_for_timeout(900)
        page.screenshot(path=str(SHOTS / "live-landing-1920.png"))

        page.wait_for_timeout(600)
        check("허브 내비 연동", page.evaluate("Boolean(window.__hubNavLoaded)"))
        net = [e for e in errors if "duckdb" not in e.lower() and "jsdelivr" not in e.lower()]
        check("라이브 콘솔 오류 0", not net, "; ".join(net[:2])[:120])
        b.close()

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\n{passed}/{len(results)} 통과")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
