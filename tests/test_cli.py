"""파이프라인 전체 실행 테스트 — CLI 로 끝까지 돌려 산출물을 확인한다."""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

SKIP = "sweetviz,profile,ge,png,kaleido"


def test_cli_runs_end_to_end(tmp_path):
    out = tmp_path / "out"
    proc = subprocess.run(
        [sys.executable, str(ROOT / "analyze.py"), "--out", str(out), "--skip", SKIP],
        cwd=ROOT, capture_output=True, text=True, timeout=600)
    assert proc.returncode in (0, 2), proc.stdout[-1500:]
    # 보고서·엑셀·PDF·HTML 이 만들어진다 (CSV가 없으면 합성 샘플을 만들어 진행)
    for name in ("analysis.xlsx", "analysis_report.html", "analysis_report.pdf", "README.md"):
        assert (out / name).exists(), name
    assert "완료 요약" in proc.stdout
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert "분석 산출물 안내" in readme


def test_cli_reads_given_csv(tmp_path):
    import csv
    csv_path = tmp_path / "input.csv"
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["지역", "세부지역", "기간", "값"])
        for region, subs in {"서울": ["강남구", "노원구"], "경기": ["평택시", "안성시"]}.items():
            for sub in subs:
                for m in range(1, 25):
                    w.writerow([region, sub, f"2023-{m:02d}-01" if m <= 12 else f"2024-{m-12:02d}-01",
                                100 + m])
    out = tmp_path / "out2"
    proc = subprocess.run([sys.executable, str(ROOT / "analyze.py"), str(csv_path),
                           "--out", str(out), "--skip", SKIP],
                          cwd=ROOT, capture_output=True, text=True, timeout=600)
    assert proc.returncode in (0, 2)
    html = (out / "analysis_report.html").read_text(encoding="utf-8")
    assert "input.csv" in html
    assert "합성 샘플 데이터" not in html  # 실데이터 경로에서는 경고가 붙지 않는다
