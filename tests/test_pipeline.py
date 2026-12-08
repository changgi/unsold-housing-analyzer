"""분석 파이프라인 단위 테스트 — 회수본(analyze.py)의 각 단계를 직접 부른다.

무거운 선택 단계(Sweetviz·ydata-profiling·Great Expectations·kaleido)는
설치돼 있지 않아도 되도록 건너뛴다. 핵심은 적재·정규화·집계·시각화·내보내기다.
"""
from __future__ import annotations

import csv
import pathlib
import sys

import pandas as pd
import polars as pl
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import analyze  # noqa: E402


@pytest.fixture(scope="module")
def sample_csv(tmp_path_factory) -> pathlib.Path:
    out = tmp_path_factory.mktemp("data")
    return analyze.make_sample_csv(out / "sample.csv", months=30, seed=7)


@pytest.fixture(scope="module")
def loaded(sample_csv):
    return analyze.load_polars(sample_csv)


# ── 합성 샘플 ────────────────────────────────────────────────────────────────
def test_sample_csv_has_expected_schema(sample_csv):
    with open(sample_csv, encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    assert rows, "샘플이 비었다"
    assert set(rows[0]) == {"지역", "세부지역", "기간", "값"}
    assert any(r["세부지역"] == "계" for r in rows), "시도 합계행이 있어야 한다"
    assert all(int(r["값"]) >= 0 for r in rows)


def test_sample_is_deterministic(tmp_path):
    a = analyze.make_sample_csv(tmp_path / "a.csv", months=12, seed=3)
    b = analyze.make_sample_csv(tmp_path / "b.csv", months=12, seed=3)
    assert a.read_bytes() == b.read_bytes()


def test_resolve_csv_creates_sample_when_missing(tmp_path, monkeypatch):
    # 작업 폴더에 CSV가 하나도 없을 때만 합성 샘플을 만든다
    monkeypatch.chdir(tmp_path)
    path, is_sample = analyze.resolve_csv(str(tmp_path / "nope.csv"), tmp_path)
    assert is_sample is True
    assert path.exists() and path.name.startswith("sample_")


def test_resolve_csv_uses_given_file(sample_csv, tmp_path):
    path, is_sample = analyze.resolve_csv(str(sample_csv), tmp_path)
    assert path == sample_csv and is_sample is False


# ── 적재·정규화 ──────────────────────────────────────────────────────────────
def test_load_normalizes_schema(loaded):
    df, enc = loaded
    assert isinstance(df, pl.DataFrame)
    assert enc in {"utf-8-sig", "utf-8", "cp949", "euc-kr"}
    assert {"지역", "세부지역", "기간", "값", "합계행"} <= set(df.columns)
    assert df["기간"].str.contains(r"^\d{4}-\d{2}$").all()
    assert df["지역"].n_unique() >= 10
    assert "합계행" in df.columns


def test_load_accepts_cp949_and_compact_period(tmp_path):
    p = tmp_path / "cp949.csv"
    with open(p, "w", encoding="cp949", newline="") as fh:
        fh.write("시도,시군구,년월,호수\n")
        fh.write("서울특별시,강남구,202301,120\n")
        fh.write("서울특별시,강남구,202302,130\n")
        fh.write("강원특별자치도,원주시,202301,40\n")
    df, enc = analyze.load_polars(p)
    assert enc == "cp949"
    # 적재 후 지역·세부지역·기간 순으로 정렬된다
    assert df["지역"].to_list() == ["강원", "서울", "서울"]
    assert df["기간"].to_list() == ["2023-01", "2023-01", "2023-02"]
    assert set(df["세부지역"].to_list()) == {"강남구", "원주시"}


def test_load_drops_duplicates_and_negative(tmp_path):
    p = tmp_path / "dup.csv"
    p.write_text("지역,세부지역,기간,값\n서울,강남구,2023-01,10\n서울,강남구,2023-01,10\n서울,강남구,2023-02,-5\n",
                 encoding="utf-8")
    df, _ = analyze.load_polars(p)
    assert df.height == 2
    assert (df["값"] >= 0).all()


def test_load_rejects_unknown_columns(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("a,b,c,d\n1,2,3,4\n", encoding="utf-8")
    with pytest.raises(RuntimeError):
        analyze.load_polars(p)


# ── DuckDB 집계 ──────────────────────────────────────────────────────────────
def test_duckdb_analysis_shapes(loaded):
    df, _ = loaded
    agg = analyze.duckdb_analysis(df)
    assert set(agg) == {"national", "region_month", "region_latest", "sub_top", "momyoy", "region_change"}
    nat = agg["national"]
    assert {"기간", "전국"} <= set(nat.columns)
    assert nat["기간"].is_monotonic_increasing
    assert (nat["전국"] > 0).all()
    assert len(agg["region_latest"]) >= 10
    assert len(agg["sub_top"]) <= 15
    assert {"MoM(%)", "YoY(%)"} <= set(agg["momyoy"].columns)


def test_national_equals_sum_of_regions(loaded):
    df, _ = loaded
    agg = analyze.duckdb_analysis(df)
    latest = agg["national"].iloc[-1]
    region_sum = agg["region_latest"]["값"].sum()
    assert latest["전국"] == pytest.approx(region_sum, rel=1e-6)


def test_mom_matches_manual(loaded):
    df, _ = loaded
    agg = analyze.duckdb_analysis(df)
    nat = agg["national"]
    my = agg["momyoy"].set_index("기간")
    if len(nat) < 13:
        pytest.skip("개월 수 부족")
    i = len(nat) - 1
    cur, prev = nat["전국"].iloc[i], nat["전국"].iloc[i - 1]
    assert my.loc[nat["기간"].iloc[i], "MoM(%)"] == pytest.approx((cur / prev - 1) * 100, rel=1e-6)


# ── 시각화·내보내기 ──────────────────────────────────────────────────────────
def test_build_figures_count(loaded):
    df, _ = loaded
    figs = analyze.build_figures(analyze.duckdb_analysis(df))
    assert len(figs) == 7
    assert all(f.data for f in figs.values()), "빈 그림이 있으면 안 된다"


def test_export_excel_and_html(loaded, tmp_path):
    df, _ = loaded
    pdf = df.to_pandas()
    agg = analyze.duckdb_analysis(df)
    meta = {"file": "sample.csv", "rows": df.height, "regions": df["지역"].n_unique(),
            "is_sample": True, "now": "2026-12-08 11:00"}
    xlsx = analyze.export_excel(pdf, agg, None, tmp_path)
    assert xlsx.exists() and xlsx.stat().st_size > 10_000

    figs = analyze.build_figures(agg)
    divs = analyze.export_figures(figs, tmp_path, do_png=False)
    html = analyze.export_html(divs, agg, None, meta, {}, tmp_path)
    text = html.read_text(encoding="utf-8")
    assert "미분양 주택현황 종합 분석 보고서" in text
    assert "<html" in text and "</html>" in text
    assert "합성 샘플" in text


def test_export_pdf_with_korean_font(loaded, tmp_path):
    df, _ = loaded
    pdf = df.to_pandas()
    agg = analyze.duckdb_analysis(df)
    meta = {"file": "sample.csv", "rows": df.height, "regions": df["지역"].n_unique(),
            "is_sample": True, "now": "2026-12-08 11:00"}
    out = analyze.export_pdf(pdf, agg, None, tmp_path, meta)
    if out is None:
        pytest.skip("한글 폰트 없음")
    assert out.read_bytes()[:4] == b"%PDF"


def test_region_change_signs(loaded):
    df, _ = loaded
    agg = analyze.duckdb_analysis(df)
    rc = agg["region_change"].dropna(subset=["증감률(%)"])
    assert not rc.empty
    assert rc["증감률(%)"].abs().max() < 500  # 합성 랜덤워크의 상식 범위
