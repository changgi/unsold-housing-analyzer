#!/usr/bin/env python3
"""화면 실조작 검증 (Playwright) — 22항목.

정적 서버를 이 프로세스 안에서 띄우고 실제 브라우저로 CSV(합성)를 올려
10개 탭·지도·SQL·프리셋·내보내기·인쇄를 눌러 확인한다.

사용법: python scripts/e2e_check.py [--shots snapshots]
"""
from __future__ import annotations

import csv
import functools
import http.server
import os
import pathlib
import socketserver
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

for cand in (pathlib.Path("/workspace/pwlibs"), pathlib.Path.home() / "pwlibs"):
    if cand.exists():
        os.environ["LD_LIBRARY_PATH"] = str(cand) + ":" + os.environ.get("LD_LIBRARY_PATH", "")

from playwright.sync_api import sync_playwright  # noqa: E402

TABS = ["dashboard", "quality", "stats", "eda", "timeseries", "region", "map", "sql", "rawdata", "insights"]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def make_csv(path: pathlib.Path) -> pathlib.Path:
    """브라우저에 올릴 합성 CSV — analyze.py 를 부르지 않고 여기서 바로 만든다."""
    import random
    rng = random.Random(20261208)
    regions = {"서울": ["강남구", "노원구", "종로구"], "부산": ["해운대구", "사상구"],
               "경기": ["평택시", "안성시", "이천시"], "충북": ["청주시"], "경남": ["창원시"]}
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["지역", "세부지역", "기간", "값"])
        for region, subs in regions.items():
            for sub in subs:
                base = rng.randint(80, 1800)
                for y, m in [(2023, m) for m in range(1, 13)] + [(2024, m) for m in range(1, 13)]:
                    base = max(0, base * (1 + rng.gauss(0, 0.05)))
                    w.writerow([region, sub, f"{y}-{m:02d}-01", int(base)])
    return path


def main() -> int:
    shots = ROOT / (sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else "snapshots")
    shots.mkdir(parents=True, exist_ok=True)
    csv_path = make_csv(ROOT / "data" / "e2e_sample.csv")
    # 보고용 스크린샷은 17개 시도·36개월 샘플로 (그림이 비지 않도록)
    demo_csv = ROOT / "data" / "sample_unsold_housing.csv"
    if not demo_csv.exists() or demo_csv.stat().st_size < 50_000:
        import analyze
        analyze.make_sample_csv(demo_csv, months=36, seed=20261208)

    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"

    results = []
    def check(name, ok, detail=""):
        results.append((name, bool(ok), detail))
        print(("  ✓ " if ok else "  ✗ ") + name + (f" — {detail}" if detail else ""))

    console_errors, page_errors = [], []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1500, "height": 950})
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.on("dialog", lambda d: d.accept("e2e 프리셋") if d.type == "prompt" else d.accept())
        page.goto(base + "index.html", wait_until="load")
        page.wait_for_timeout(800)

        # 1. 랜딩
        check("랜딩 표시", page.is_visible("#dropzone") and page.locator("h1").count() == 1,
              page.title()[:40])

        # 2. 합성 샘플 체험
        page.click("text=합성 샘플 데이터로 체험하기")
        page.wait_for_selector("#kpiStrip .kpi", timeout=40000)
        kpi = page.locator("#kpiStrip .kpi").count()
        check("샘플 부트 → KPI", kpi >= 4, f"KPI {kpi}개")

        # 3. 파일 이름 표시
        chip = page.locator("#fileChipText").inner_text()
        check("데이터 출처 표시", "합성" in chip or "sample" in chip.lower(), chip[:30])

        # 4. 실데이터 업로드
        page.goto(base + "index.html", wait_until="load")
        page.set_input_files("#fileInput", str(csv_path))
        page.wait_for_selector("#kpiStrip .kpi", timeout=40000)
        check("CSV 업로드 → 분석", page.locator("#kpiStrip .kpi").count() >= 4,
              page.locator("#fileChipText").inner_text()[:28])

        # 5. 필터 패널이 채워졌는가
        regions = page.locator("#fltRegions input").count()
        periods = page.locator("#fltFrom option").count()
        check("필터 도메인", regions >= 5 and periods >= 12, f"지역 {regions} · 기간 {periods}")

        # 6~15. 10개 탭 순회
        for tab in TABS:
            page.click(f'button[data-tab="{tab}"]')
            page.wait_for_timeout(900)
            active = page.locator(f"#tab-{tab}.active").count()
            check(f"탭 · {tab}", active == 1)

        # 16. 지도 렌더 (로컬 GeoJSON)
        page.click('button[data-tab="map"]')
        page.wait_for_timeout(2500)
        plotted = page.locator("#mapChoro .js-plotly-plot, #mapChoro .plot-container").count()
        note = page.locator("#mapNote").inner_text() if page.locator("#mapNote").count() else ""
        check("지도 Choropleth", plotted > 0, note.replace("\n", " ")[:60])

        # 17. SQL 탭 (DuckDB-WASM · 네트워크 필요)
        page.click('button[data-tab="sql"]')
        sql_ok = False
        try:
            page.wait_for_function(
                "document.querySelector('#sqlMeta') && /행|row/i.test(document.querySelector('#sqlMeta').textContent)",
                timeout=90000)
            meta = page.locator("#sqlMeta").inner_text()
            sql_ok = "행" in meta
            detail = meta
        except Exception:
            detail = page.locator("#sqlStatus").inner_text()[:80]
        check("SQL 콘솔 (DuckDB-WASM)", sql_ok, detail)

        # 18. 프리셋 저장
        page.click('button[data-tab="dashboard"]')
        page.wait_for_timeout(400)
        page.evaluate("Filters.regionAll(false)")
        first = page.locator("#fltRegions input").first
        first.check()
        page.evaluate("Presets.save()")
        page.wait_for_timeout(300)
        opts = page.evaluate("[...document.querySelectorAll('#presetSelect option')].map(o=>o.value)")
        check("필터 프리셋 저장", "e2e 프리셋" in opts, str(opts)[:60])

        # 19. 내보내기 · 대시보드 스크린샷
        with page.expect_download(timeout=60000) as dl:
            page.evaluate("Exporter.dashShot()")
        shot = dl.value
        size = pathlib.Path(shot.path()).stat().st_size
        check("대시보드 스크린샷 PNG", size > 40000, f"{size//1024}KB")

        # 20. 인쇄용 리포트 iframe
        page.evaluate("Exporter.pdf()")
        page.wait_for_timeout(2500)
        has_report = page.evaluate("""(() => {
            const f = [...document.querySelectorAll('iframe')].pop();
            try { return f.contentDocument.body.innerHTML.includes('미분양 주택현황 분석 리포트'); }
            catch (e) { return false; }
        })()""")
        check("인쇄용 리포트 생성", has_report)

        # 21. 콘솔 오류 0 (DuckDB CDN 실패는 네트워크 조건으로 따로 표기)
        net = [e for e in console_errors + page_errors
               if "duckdb" not in e.lower() and "jsdelivr" not in e.lower()]
        check("콘솔·페이지 오류 0", not net, "; ".join(net[:2])[:120])

        # 22. 390px 앱 화면 가로 넘침 0
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(800)
        overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        check("390px 앱 넘침 0", overflow <= 1, f"{overflow}px")

        # 스크린샷 (17개 시도 샘플로 다시 올려 그림이 채워진 상태를 남긴다)
        page.set_viewport_size({"width": 1920, "height": 1080})
        page.goto(base + "index.html", wait_until="load")
        page.set_input_files("#fileInput", str(demo_csv))
        page.wait_for_selector("#kpiStrip .kpi", timeout=60000)
        page.wait_for_timeout(1800)
        page.screenshot(path=str(shots / "app-dashboard-1920.png"))
        page.click('button[data-tab="map"]')
        page.wait_for_timeout(2200)
        page.screenshot(path=str(shots / "app-map-1920.png"))
        page.set_viewport_size({"width": 390, "height": 844})
        page.click('button[data-tab="dashboard"]')
        page.wait_for_timeout(700)
        page.screenshot(path=str(shots / "app-dashboard-390.png"))
        page.goto(base + "index.html", wait_until="load")
        page.wait_for_timeout(600)
        page.screenshot(path=str(shots / "app-landing-390.png"))

        browser.close()

    httpd.shutdown()
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\n{passed}/{len(results)} 통과")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
