#!/usr/bin/env python3
"""화면과 파이프라인의 숫자가 같은지 대조한다 (parity).

같은 CSV를 두 길로 통과시킨다.
  · 화면  : 브라우저에서 CSV를 올려 KPI 카드의 값을 DOM에서 읽는다
  · 파이프라인: analyze.py 의 Polars → DuckDB 집계로 같은 값을 계산한다

두 값이 어긋나면 보고서와 화면이 서로 다른 말을 하게 되므로, 이 대조가
배포 전 게이트가 된다(허용 오차: 화면 표시 반올림 1%).

사용법: python scripts/parity_check.py
"""
from __future__ import annotations

import functools
import http.server
import os
import pathlib
import re
import socketserver
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

for cand in (pathlib.Path("/workspace/pwlibs"), pathlib.Path.home() / "pwlibs"):
    if cand.exists():
        os.environ["LD_LIBRARY_PATH"] = str(cand) + ":" + os.environ.get("LD_LIBRARY_PATH", "")

import analyze  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def python_numbers(csv_path: pathlib.Path) -> dict:
    df, _ = analyze.load_polars(csv_path)
    agg = analyze.duckdb_analysis(df)
    nat = agg["national"]
    my = agg["momyoy"]
    latest = nat.iloc[-1]
    last = my.iloc[-1]
    top = agg["sub_top"].iloc[0] if len(agg["sub_top"]) else None
    return {
        "기간": latest["기간"],
        "전국": float(latest["전국"]),
        "MoM": float(last["MoM(%)"]) if last["MoM(%)"] == last["MoM(%)"] else None,
        "YoY": float(last["YoY(%)"]) if last["YoY(%)"] == last["YoY(%)"] else None,
        "최다 시군구": (top["세부지역"], float(top["값"])) if top is not None else None,
    }


def to_num(text: str) -> float | None:
    m = re.search(r"-?[\d,]+(?:\.\d+)?", text or "")
    return float(m.group(0).replace(",", "")) if m else None


def main() -> int:
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    csv_path = data_dir / "parity_sample.csv"
    analyze.make_sample_csv(csv_path, months=36, seed=20261208)
    py = python_numbers(csv_path)

    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"

    failures = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1500, "height": 950})
        page.goto(base + "index.html", wait_until="load")
        page.set_input_files("#fileInput", str(csv_path))
        page.wait_for_selector("#kpiStrip .kpi", timeout=60000)
        page.wait_for_timeout(600)
        cards = page.evaluate("""[...document.querySelectorAll('#kpiStrip .kpi')].map(k => ({
            label: k.querySelector('.k-label')?.textContent?.trim() || '',
            value: k.querySelector('.k-value')?.textContent?.trim() || '',
            delta: k.querySelector('.k-delta')?.textContent?.trim() || ''}))""")
        browser.close()
    httpd.shutdown()

    def report(name: str, py_val, web_val, ok: bool) -> None:
        nonlocal failures
        mark = "✓" if ok else "✗"
        print(f"  {mark} {name}: 파이프라인 {py_val} · 화면 {web_val}")
        if not ok:
            failures += 1

    # 전국 미분양
    card = next((c for c in cards if c["label"].startswith("전국 미분양")), None)
    web_total = to_num(card["value"]) if card else None
    report("최신월 전국", f"{py['전국']:,.0f}", f"{web_total}", web_total is not None
           and abs(web_total - py["전국"]) <= max(1.0, py["전국"] * 0.001))
    report("최신월 기간", py["기간"], card["label"] if card else "-",
           bool(card) and py["기간"] in card["label"])

    # MoM / YoY (카드의 delta 텍스트)
    mom_card = cards[0] if cards else None
    mom_web = to_num(mom_card["delta"]) if mom_card else None
    report("MoM(%)", f"{py['MoM']:+.2f}" if py["MoM"] is not None else None,
           mom_card["delta"] if mom_card else None,
           mom_web is not None and py["MoM"] is not None and abs(mom_web - py["MoM"]) < 0.2)

    yoy_card = next((c for c in cards if "전년" in c["label"]), None)
    yoy_web = to_num(yoy_card["value"]) if yoy_card else None
    if py["YoY"] is None:
        print("  – YoY: 데이터 기간이 12개월 미만이라 비교 생략")
    else:
        report("YoY(%)", f"{py['YoY']:+.2f}", yoy_card["value"] if yoy_card else None,
               yoy_web is not None and abs(yoy_web - py["YoY"]) < 0.2)

    # 최다 시군구
    top_card = next((c for c in cards if c["label"].startswith("최다 시군구")), None)
    if top_card and py["최다 시군구"]:
        name, value = py["최다 시군구"]
        web_val = to_num(top_card["delta"])
        report("최다 시군구 값", f"{value:,.0f}", top_card["delta"],
               web_val is not None and abs(web_val - value) <= max(1.0, value * 0.001))
        report("최다 시군구 이름", name, top_card["value"], name == top_card["value"])

    print("\n" + ("PASS — 화면과 보고서가 같은 숫자를 말한다" if failures == 0
                  else f"FAIL — {failures}건 불일치"))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
