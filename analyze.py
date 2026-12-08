#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════
 미분양 주택현황 자동 분석 파이프라인 (analyze.py)
═══════════════════════════════════════════════════════════════════════════
 웹앱(index.html)과 짝을 이루는 서버측 심층 분석 도구.

 수행 단계
   [1] 데이터 적재      : Polars (UTF-8 / CP949 / EUC-KR 자동 감지)
                          CSV가 없으면 합성 샘플 데이터를 생성해 계속 진행
   [2] 전처리           : 컬럼 표준화 · 지역명 정규화 · 결측/중복 제거
   [3] 고속 집계        : DuckDB (SQL 윈도 함수로 MoM/YoY, 순위, 피벗)
   [4] 품질 검증        : Great Expectations (기대치 스위트 8종)
   [5] 자동 프로파일링  : Sweetviz  → sweetviz_report.html
                          ydata-profiling → profiling_report.html
   [6] 시각화           : 전부 Plotly (인터랙티브 HTML + kaleido PNG)
   [7] 내보내기         : Excel(4시트) · PDF 보고서 · 종합 HTML 보고서

 사용법
   python analyze.py                          # ./data/*.csv 자동 탐색
   python analyze.py 경로/파일.csv            # 파일 지정
   python analyze.py --out results            # 출력 폴더 지정
   python analyze.py --skip sweetviz,profile  # 특정 단계 건너뛰기
                     (sweetviz | profile | ge | pdf | excel | html | png)
═══════════════════════════════════════════════════════════════════════════
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import os
import sys
import time
import traceback
import urllib.request
import warnings
from datetime import datetime
from pathlib import Path

warnings.filterwarnings("ignore")

import duckdb
import numpy as np
import pandas as pd
import polars as pl
import plotly.graph_objects as go
import plotly.io as pio

# ────────────────────────────────────────────────────────────────────────
# 상수
# ────────────────────────────────────────────────────────────────────────
KFONT = "Noto Sans CJK KR, NanumGothic, Malgun Gothic, AppleGothic, sans-serif"
INK, RISK, GOOD, ACCENT = "#16233B", "#E8590C", "#0CA678", "#3056D3"

REGION_NORM = {
    "서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구",
    "인천광역시": "인천", "광주광역시": "광주", "대전광역시": "대전",
    "울산광역시": "울산", "세종특별자치시": "세종", "경기도": "경기",
    "강원도": "강원", "강원특별자치도": "강원", "충청북도": "충북",
    "충청남도": "충남", "전라북도": "전북", "전북특별자치도": "전북",
    "전라남도": "전남", "경상북도": "경북", "경상남도": "경남",
    "제주도": "제주", "제주특별자치도": "제주",
}
SIDO17 = ["서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종",
          "경기", "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주"]

# 컬럼 자동 매핑 후보 (KOSIS 원본·간이 CSV 모두 수용)
COL_CANDS = {
    "region": ["지역", "C1_NM", "시도", "sido", "region"],
    "sub":    ["세부지역", "C2_NM", "시군구", "sub", "subregion"],
    "period": ["기간", "PRD_DE", "period", "date", "년월"],
    "value":  ["값", "DT", "value", "미분양", "호수"],
}

FONT_PATHS = [  # PDF용 한글 TTF 탐색 경로 (위→아래 순서)
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
    "/usr/share/fonts/truetype/google-fonts/NanumGothic-Regular.ttf",
    "C:/Windows/Fonts/malgun.ttf",
    "C:/Windows/Fonts/NanumGothic.ttf",
    "/Library/Fonts/NanumGothic.ttf",
    str(Path.home() / ".fonts/NanumGothic.ttf"),
]
FONT_URL = "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/nanumgothic/NanumGothic-Regular.ttf"


def log(msg: str) -> None:
    print(f"  {msg}", flush=True)


def section(title: str) -> None:
    print(f"\n{'─' * 68}\n▶ {title}\n{'─' * 68}", flush=True)


# ════════════════════════════════════════════════════════════════════════
# [1] 데이터 확보 — CSV가 없어도 동작 (합성 샘플 생성)
# ════════════════════════════════════════════════════════════════════════
def make_sample_csv(path: Path, months: int = 40, seed: int = 42) -> Path:
    """실데이터가 없을 때 스키마 호환 합성 샘플을 생성한다(랜덤워크 + 계절성)."""
    rng = np.random.default_rng(seed)
    subs = {
        "서울": ["종로구", "강남구", "노원구"], "부산": ["해운대구", "사상구", "기장군"],
        "대구": ["달서구", "수성구", "북구"], "인천": ["연수구", "서구", "미추홀구"],
        "경기": ["평택시", "안성시", "이천시", "용인시"], "강원": ["원주시", "속초시"],
        "충북": ["청주시", "음성군"], "충남": ["아산시", "천안시"], "전북": ["군산시", "전주시"],
        "전남": ["광양시", "무안군"], "경북": ["포항시", "경주시", "구미시"],
        "경남": ["창원시", "거제시", "김해시"], "제주": ["제주시", "서귀포시"],
        "광주": ["광산구", "북구"], "대전": ["유성구", "서구"], "울산": ["남구", "울주군"],
        "세종": ["세종시"],
    }
    periods = pd.period_range("2023-01", periods=months, freq="M")
    rows = []
    for region, sublist in subs.items():
        for sub in sublist:
            base = float(rng.integers(30, 2500))
            drift = rng.normal(0, 0.04)
            for i, p in enumerate(periods):
                seasonal = 1 + 0.08 * np.sin(2 * np.pi * (p.month / 12))
                base = max(0.0, base * (1 + drift + rng.normal(0, 0.06)) * seasonal ** 0.1)
                rows.append({"지역": region, "세부지역": sub,
                             "기간": f"{p.year}-{p.month:02d}-01", "값": int(base)})
    df = pd.DataFrame(rows)
    # 시도 '계' 행 추가 (실데이터 구조 동일화)
    tot = df.groupby(["지역", "기간"], as_index=False)["값"].sum()
    tot["세부지역"] = "계"
    df = pd.concat([tot[["지역", "세부지역", "기간", "값"]], df], ignore_index=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    log(f"합성 샘플 생성 → {path}  ({len(df):,}행, {months}개월, 시도 {len(subs)}개)")
    return path


def resolve_csv(arg_path: str | None, out_dir: Path) -> tuple[Path, bool]:
    """CSV 경로를 결정한다. (경로, 샘플여부) 반환."""
    if arg_path:
        p = Path(arg_path)
        if p.exists():
            return p, False
        log(f"⚠ 지정한 파일이 없습니다: {p}")
    # 관례적 위치 자동 탐색
    for pat in ("data/*.csv", "*.csv", "/mnt/user-data/uploads/*.csv"):
        hits = sorted(glob.glob(pat))
        hits = [h for h in hits if "sample_" not in h]
        if hits:
            log(f"CSV 자동 탐색: {hits[0]}")
            return Path(hits[0]), False
    log("⚠ 분석할 CSV를 찾지 못해 합성 샘플 데이터로 진행합니다.")
    return make_sample_csv(out_dir / "sample_unsold_housing.csv"), True


# ════════════════════════════════════════════════════════════════════════
# [2] Polars 적재 + 전처리
# ════════════════════════════════════════════════════════════════════════
def load_polars(path: Path) -> tuple[pl.DataFrame, str]:
    raw = path.read_bytes()
    text, enc = None, None
    for e in ("utf-8-sig", "cp949", "euc-kr"):
        try:
            text = raw.decode(e)
            enc = e
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        raise RuntimeError("지원하지 않는 인코딩입니다 (UTF-8/CP949/EUC-KR 모두 실패).")

    df = pl.read_csv(io.StringIO(text), infer_schema_length=2000,
                     null_values=["", "-", "NA", "N/A"])
    log(f"적재 완료: {df.height:,}행 × {df.width}열 (인코딩: {enc})")

    # ── 컬럼 자동 매핑 ──
    mapping = {}
    for key, cands in COL_CANDS.items():
        for c in cands:
            if c in df.columns:
                mapping[key] = c
                break
    missing = [k for k in COL_CANDS if k not in mapping]
    if missing:
        raise RuntimeError(f"필수 컬럼을 찾지 못했습니다: {missing} / 실제 컬럼: {df.columns}")

    df = df.select(
        pl.col(mapping["region"]).cast(pl.Utf8).str.strip_chars().alias("지역"),
        pl.col(mapping["sub"]).cast(pl.Utf8).str.strip_chars().alias("세부지역"),
        pl.col(mapping["period"]).cast(pl.Utf8).str.strip_chars().alias("기간_raw"),
        pl.col(mapping["value"]).cast(pl.Float64, strict=False).alias("값"),
    )

    # 기간 표준화: 2023-01-01 / 202301 / 2023-01 → "2023-01"
    df = df.with_columns(
        pl.when(pl.col("기간_raw").str.contains(r"^\d{6}$"))
          .then(pl.col("기간_raw").str.slice(0, 4) + "-" + pl.col("기간_raw").str.slice(4, 2))
          .otherwise(pl.col("기간_raw").str.slice(0, 7))
          .alias("기간")
    ).drop("기간_raw")

    # 지역명 정규화 + 파생 컬럼
    df = (df
          .with_columns(pl.col("지역").replace(REGION_NORM).alias("지역"))
          .with_columns((pl.col("세부지역") == "계").alias("합계행"))
          .filter(pl.col("값").is_not_null() & pl.col("기간").str.contains(r"^\d{4}-\d{2}$"))
          .unique(subset=["지역", "세부지역", "기간"], keep="first")
          .with_columns(pl.col("값").clip(lower_bound=0))
          .sort(["지역", "세부지역", "기간"]))
    log(f"전처리 완료: {df.height:,}행 · 시도 {df['지역'].n_unique()}개 · "
        f"기간 {df['기간'].min()} ~ {df['기간'].max()}")
    return df, enc


# ════════════════════════════════════════════════════════════════════════
# [3] DuckDB 고속 집계
# ════════════════════════════════════════════════════════════════════════
def duckdb_analysis(df: pl.DataFrame) -> dict[str, pd.DataFrame]:
    t0 = time.perf_counter()
    con = duckdb.connect()
    con.register("unsold", df.to_arrow())

    q = {}
    # 전국 월별 (합계행 우선, 없으면 시군구 합산)
    q["national"] = """
        WITH tot AS (SELECT 기간, SUM(값) v FROM unsold WHERE 합계행 GROUP BY 기간),
             sub AS (SELECT 기간, SUM(값) v FROM unsold WHERE NOT 합계행 GROUP BY 기간)
        SELECT COALESCE(t.기간, s.기간) AS 기간, COALESCE(t.v, s.v) AS 전국
        FROM tot t FULL OUTER JOIN sub s USING(기간) ORDER BY 기간"""
    # 시도 × 월 피벗 소스
    q["region_month"] = """
        SELECT 지역, 기간, SUM(값) AS 값 FROM unsold WHERE 합계행
        GROUP BY 지역, 기간 ORDER BY 지역, 기간"""
    # 최신월 시도 순위
    q["region_latest"] = """
        WITH m AS (SELECT MAX(기간) mx FROM unsold)
        SELECT 지역, SUM(값) AS 값 FROM unsold, m
        WHERE 합계행 AND 기간 = m.mx GROUP BY 지역 ORDER BY 값 DESC"""
    # 최신월 시군구 Top 15
    q["sub_top"] = """
        WITH m AS (SELECT MAX(기간) mx FROM unsold)
        SELECT 지역, 세부지역, 값 FROM unsold, m
        WHERE NOT 합계행 AND 기간 = m.mx ORDER BY 값 DESC LIMIT 15"""
    # 전국 MoM / YoY (윈도 함수)
    q["momyoy"] = """
        WITH nat AS (
          WITH tot AS (SELECT 기간, SUM(값) v FROM unsold WHERE 합계행 GROUP BY 기간),
               sub AS (SELECT 기간, SUM(값) v FROM unsold WHERE NOT 합계행 GROUP BY 기간)
          SELECT COALESCE(t.기간, s.기간) AS 기간, COALESCE(t.v, s.v) AS v
          FROM tot t FULL OUTER JOIN sub s USING(기간))
        SELECT 기간, v AS 전국,
               100.0*(v/LAG(v, 1) OVER(ORDER BY 기간)-1)  AS "MoM(%)",
               100.0*(v/LAG(v,12) OVER(ORDER BY 기간)-1)  AS "YoY(%)"
        FROM nat ORDER BY 기간"""
    # 시도별 최근 12개월 증감률
    q["region_change"] = """
        WITH rm AS (SELECT 지역, 기간, SUM(값) v FROM unsold WHERE 합계행 GROUP BY 지역, 기간),
             r  AS (SELECT 지역, v, LAG(v,12) OVER(PARTITION BY 지역 ORDER BY 기간) v12,
                           ROW_NUMBER() OVER(PARTITION BY 지역 ORDER BY 기간 DESC) rn FROM rm)
        SELECT 지역, v AS 최신값, v12 AS "12개월전",
               100.0*(v/NULLIF(v12,0)-1) AS "증감률(%)"
        FROM r WHERE rn = 1 ORDER BY "증감률(%)" DESC"""

    out = {k: con.execute(sql).df() for k, sql in q.items()}
    con.close()
    ms = (time.perf_counter() - t0) * 1000
    log(f"DuckDB 집계 6종 완료 — {ms:.1f} ms (윈도 함수 MoM/YoY 포함)")
    return out


# ════════════════════════════════════════════════════════════════════════
# [4] Great Expectations 데이터 품질 검증
# ════════════════════════════════════════════════════════════════════════
def ge_validate(pdf: pd.DataFrame, out_dir: Path) -> dict:
    import great_expectations as gx
    ctx = gx.get_context(mode="ephemeral")
    bd = (ctx.data_sources.add_pandas("pandas")
          .add_dataframe_asset(name="unsold")
          .add_batch_definition_whole_dataframe("bd"))
    E = gx.expectations
    suite = ctx.suites.add(gx.ExpectationSuite(name="unsold_suite"))
    for exp in [
        E.ExpectTableColumnsToMatchSet(column_set=["지역", "세부지역", "기간", "값", "합계행"],
                                       exact_match=False),
        E.ExpectTableRowCountToBeBetween(min_value=1),
        E.ExpectColumnValuesToNotBeNull(column="값"),
        E.ExpectColumnValuesToBeBetween(column="값", min_value=0),
        E.ExpectColumnValuesToNotBeNull(column="지역"),
        E.ExpectColumnValuesToBeInSet(column="지역", value_set=SIDO17, mostly=0.95),
        E.ExpectColumnValuesToMatchRegex(column="기간", regex=r"^\d{4}-\d{2}$"),
        E.ExpectCompoundColumnsToBeUnique(column_list=["지역", "세부지역", "기간"]),
    ]:
        suite.add_expectation(exp)

    vd = ctx.validation_definitions.add(
        gx.ValidationDefinition(name="v", data=bd, suite=suite))
    res = vd.run(batch_parameters={"dataframe": pdf})

    rows = []
    for r in res.results:
        info = r.result or {}
        rows.append({
            "기대치": r.expectation_config.type,
            "대상": r.expectation_config.kwargs.get("column")
                   or ",".join(r.expectation_config.kwargs.get("column_list", [])) or "(테이블)",
            "성공": bool(r.success),
            "검사행": info.get("element_count", ""),
            "위반행": info.get("unexpected_count", ""),
            "위반율(%)": round(info["unexpected_percent"], 3) if info.get("unexpected_percent") is not None else "",
        })
    summary = {"suite": "unsold_suite", "success": bool(res.success),
               "passed": sum(r["성공"] for r in rows), "total": len(rows),
               "results": rows, "run_at": datetime.now().isoformat(timespec="seconds")}
    (out_dir / "ge_validation.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"Great Expectations: {summary['passed']}/{summary['total']} 기대치 통과 "
        f"→ {'✅ 전체 성공' if summary['success'] else '⚠ 일부 실패'}  (ge_validation.json)")
    return summary


# ════════════════════════════════════════════════════════════════════════
# [5] 자동 프로파일링 리포트
# ════════════════════════════════════════════════════════════════════════
def run_sweetviz(pdf: pd.DataFrame, out_dir: Path) -> Path:
    import sweetviz as sv
    rep = sv.analyze(pdf[["지역", "세부지역", "기간", "값", "합계행"]],
                     target_feat="값", pairwise_analysis="off")
    p = out_dir / "sweetviz_report.html"
    rep.show_html(str(p), open_browser=False, layout="vertical")
    log(f"Sweetviz 리포트 → {p.name} ({p.stat().st_size/1024:.0f} KB)")
    return p


def run_profiling(pdf: pd.DataFrame, out_dir: Path) -> Path:
    from ydata_profiling import ProfileReport
    prof = ProfileReport(
        pdf[["지역", "세부지역", "기간", "값", "합계행"]],
        title="미분양 주택현황 — ydata-profiling 자동 리포트",
        minimal=True, progress_bar=False,
        correlations={"pearson": {"calculate": True}},
    )
    p = out_dir / "profiling_report.html"
    prof.to_file(p)
    log(f"ydata-profiling 리포트 → {p.name} ({p.stat().st_size/1024:.0f} KB)")
    return p


# ════════════════════════════════════════════════════════════════════════
# [6] Plotly 시각화 (전 차트 Plotly 단일 스택)
# ════════════════════════════════════════════════════════════════════════
def base_layout(title: str) -> dict:
    return dict(
        title=dict(text=title, font=dict(size=15, family=KFONT, color=INK)),
        font=dict(family=KFONT, size=12, color=INK),
        paper_bgcolor="white", plot_bgcolor="white",
        margin=dict(l=60, r=30, t=55, b=45),
        xaxis=dict(gridcolor="#EDF0F5"), yaxis=dict(gridcolor="#EDF0F5"),
    )


def build_figures(agg: dict[str, pd.DataFrame]) -> dict[str, go.Figure]:
    figs = {}
    nat, my = agg["national"], agg["momyoy"]

    # 1) 전국 추이 + 3개월 이동평균
    ma = nat["전국"].rolling(3).mean()
    f = go.Figure()
    f.add_scatter(x=nat["기간"], y=nat["전국"], mode="lines+markers", name="전국 미분양",
                  line=dict(color=RISK, width=2.4), marker=dict(size=5))
    f.add_scatter(x=nat["기간"], y=ma, mode="lines", name="3개월 이동평균",
                  line=dict(color=INK, width=1.6, dash="dot"))
    f.update_layout(**base_layout("전국 미분양 추이 (호)"), hovermode="x unified")
    figs["01_national_trend"] = f

    # 2) MoM / YoY
    f = go.Figure()
    f.add_bar(x=my["기간"], y=my["MoM(%)"], name="MoM(%)",
              marker_color=[RISK if v is not None and v > 0 else GOOD for v in my["MoM(%)"]])
    f.add_scatter(x=my["기간"], y=my["YoY(%)"], name="YoY(%)", mode="lines",
                  line=dict(color=ACCENT, width=2))
    f.update_layout(**base_layout("전국 증감률 — 전월비(막대) · 전년동월비(선)"), barmode="relative")
    figs["02_mom_yoy"] = f

    # 3) 최신월 시도 순위 (가로 막대)
    rl = agg["region_latest"].sort_values("값")
    f = go.Figure(go.Bar(x=rl["값"], y=rl["지역"], orientation="h",
                         marker=dict(color=rl["값"], colorscale=[[0, "#F8D6BE"], [1, RISK]]),
                         text=rl["값"].map("{:,.0f}".format), textposition="outside"))
    f.update_layout(**base_layout("시도별 미분양 (최신월)"), height=520)
    figs["03_region_rank"] = f

    # 4) 시군구 Top 15
    st = agg["sub_top"].iloc[::-1]
    f = go.Figure(go.Bar(x=st["값"], y=st["지역"] + " " + st["세부지역"], orientation="h",
                         marker_color=RISK, text=st["값"].map("{:,.0f}".format),
                         textposition="outside"))
    f.update_layout(**base_layout("미분양 상위 15개 시·군·구 (최신월)"), height=520)
    figs["04_sub_top15"] = f

    # 5) 시도 × 월 히트맵
    rm = agg["region_month"].pivot(index="지역", columns="기간", values="값")
    rm = rm.reindex([r for r in SIDO17 if r in rm.index])
    f = go.Figure(go.Heatmap(z=rm.values, x=rm.columns, y=rm.index,
                             colorscale=[[0, "#FFFFFF"], [0.5, "#F8B57E"], [1, RISK]],
                             colorbar=dict(title="호")))
    f.update_layout(**base_layout("시도 × 월 미분양 히트맵"), height=520)
    figs["05_heatmap"] = f

    # 6) 최신월 점유율 트리맵
    rl2 = agg["region_latest"]
    f = go.Figure(go.Treemap(labels=rl2["지역"], parents=[""] * len(rl2), values=rl2["값"],
                             texttemplate="%{label}<br>%{value:,.0f}호<br>%{percentRoot:.1%}",
                             marker=dict(colors=rl2["값"], colorscale="Oranges")))
    f.update_layout(**base_layout("최신월 시도별 점유율 (Treemap)"), height=520)
    figs["06_treemap"] = f

    # 7) 시도별 12개월 증감률
    rc = agg["region_change"].dropna(subset=["증감률(%)"]).sort_values("증감률(%)")
    f = go.Figure(go.Bar(x=rc["증감률(%)"], y=rc["지역"], orientation="h",
                         marker_color=[GOOD if v < 0 else RISK for v in rc["증감률(%)"]],
                         text=rc["증감률(%)"].map("{:+.1f}%".format), textposition="outside"))
    f.update_layout(**base_layout("시도별 12개월 증감률 (%)"), height=520)
    figs["07_region_change"] = f
    return figs


def export_figures(figs: dict[str, go.Figure], out_dir: Path, do_png: bool) -> dict[str, str]:
    """PNG(kaleido) 저장 + HTML 리포트 삽입용 div 생성."""
    charts = out_dir / "charts"
    charts.mkdir(exist_ok=True)
    divs = {}
    for name, fig in figs.items():
        if do_png:
            try:
                fig.write_image(str(charts / f"{name}.png"), width=1180, height=560, scale=2)
            except Exception as e:
                log(f"⚠ PNG 저장 실패({name}): {e}")
        divs[name] = pio.to_html(fig, include_plotlyjs=False, full_html=False,
                                 default_height="480px",
                                 config={"displaylogo": False, "locale": "ko"})
    if do_png:
        log(f"차트 PNG {len(figs)}종 → charts/  (kaleido)")
    return divs


# ════════════════════════════════════════════════════════════════════════
# [7-a] Excel 내보내기
# ════════════════════════════════════════════════════════════════════════
def export_excel(pdf: pd.DataFrame, agg: dict, ge: dict | None, out_dir: Path) -> Path:
    p = out_dir / "analysis.xlsx"
    desc = pdf.loc[~pdf["합계행"], "값"].describe(percentiles=[.25, .5, .75])
    stats = pd.DataFrame({
        "통계량": ["관측수", "평균", "표준편차", "최소", "Q1", "중앙값", "Q3", "최대", "왜도", "첨도"],
        "값": [desc["count"], desc["mean"], desc["std"], desc["min"], desc["25%"],
              desc["50%"], desc["75%"], desc["max"],
              pdf.loc[~pdf["합계행"], "값"].skew(), pdf.loc[~pdf["합계행"], "값"].kurt()],
    }).round(3)
    pivot = agg["region_month"].pivot(index="지역", columns="기간", values="값").reset_index()

    with pd.ExcelWriter(p, engine="xlsxwriter") as xw:
        pdf.to_excel(xw, sheet_name="정제데이터", index=False)
        stats.to_excel(xw, sheet_name="기술통계", index=False)
        pivot.to_excel(xw, sheet_name="시도별피벗", index=False)
        agg["momyoy"].round(2).to_excel(xw, sheet_name="증감률", index=False)
        if ge:
            pd.DataFrame(ge["results"]).to_excel(xw, sheet_name="품질검증(GE)", index=False)
        wb = xw.book
        hdr = wb.add_format({"bold": True, "bg_color": INK, "font_color": "white", "border": 1})
        for name, dfx in (("정제데이터", pdf), ("기술통계", stats), ("시도별피벗", pivot)):
            ws = xw.sheets[name]
            for i, c in enumerate(dfx.columns):
                ws.write(0, i, str(c), hdr)
                ws.set_column(i, i, max(10, min(18, len(str(c)) + 6)))
    log(f"Excel 통합 문서 → {p.name} ({p.stat().st_size/1024:.0f} KB, 시트 {4 + bool(ge)}개)")
    return p


# ════════════════════════════════════════════════════════════════════════
# [7-b] PDF 분석 보고서
# ════════════════════════════════════════════════════════════════════════
def find_korean_font(out_dir: Path) -> str | None:
    for f in FONT_PATHS:
        if Path(f).exists():
            return f
    # 마지막 수단: CDN에서 나눔고딕 내려받기 (실패해도 파이프라인 계속)
    try:
        dst = out_dir / "NanumGothic.ttf"
        if not dst.exists():
            urllib.request.urlretrieve(FONT_URL, dst)
        return str(dst)
    except Exception:
        return None


def export_pdf(pdf_df: pd.DataFrame, agg: dict, ge: dict | None,
               out_dir: Path, meta: dict) -> Path | None:
    from fpdf import FPDF
    font = find_korean_font(out_dir)
    if not font:
        log("⚠ 한글 폰트를 확보하지 못해 PDF 생성을 건너뜁니다. "
            "(fonts-nanum 설치 또는 인터넷 연결 필요)")
        return None

    nat, my = agg["national"], agg["momyoy"]
    latest = nat.iloc[-1]
    mom = my.iloc[-1]["MoM(%)"]
    yoy = my.iloc[-1]["YoY(%)"]
    top = agg["sub_top"].iloc[0] if len(agg["sub_top"]) else None

    doc = FPDF(unit="mm", format="A4")
    doc.add_font("KR", "", font)
    doc.set_auto_page_break(auto=True, margin=16)

    def h1(t):
        doc.set_font("KR", size=19); doc.set_text_color(22, 35, 59)
        doc.cell(0, 11, t, new_x="LMARGIN", new_y="NEXT")
    def h2(t):
        doc.ln(2); doc.set_font("KR", size=13); doc.set_text_color(232, 89, 12)
        doc.cell(0, 8, "■ " + t, new_x="LMARGIN", new_y="NEXT")
        doc.set_text_color(22, 35, 59)
    def body(t, size=10.5):
        doc.set_font("KR", size=size); doc.multi_cell(0, 6, t)

    # 표지 + 요약
    doc.add_page()
    h1("미분양 주택현황 분석 보고서")
    doc.set_font("KR", size=9.5); doc.set_text_color(138, 148, 168)
    doc.cell(0, 6, f"원본: {meta['file']}  ·  생성: {meta['now']}  ·  "
                   f"엔진: Polars {pl.__version__} / DuckDB {duckdb.__version__}",
             new_x="LMARGIN", new_y="NEXT")
    doc.set_text_color(22, 35, 59)
    h2("핵심 지표")
    body(f"· 분석 범위: {nat['기간'].iloc[0]} ~ {latest['기간']} ({len(nat)}개월)\n"
         f"· 최신월 전국 미분양: {latest['전국']:,.0f}호"
         f" (MoM {mom:+.1f}%{'' if pd.isna(yoy) else f', YoY {yoy:+.1f}%'})\n"
         + (f"· 최다 시군구: {top['지역']} {top['세부지역']} {top['값']:,.0f}호\n" if top is not None else "")
         + f"· 데이터: {meta['rows']:,}행 · 시도 {meta['regions']}개"
         + ("  ·  ※ 합성 샘플 데이터 기반" if meta["is_sample"] else ""))

    if ge:
        h2(f"데이터 품질 검증 (Great Expectations) — {ge['passed']}/{ge['total']} 통과")
        doc.set_font("KR", size=8.5)
        w = [86, 30, 14, 20, 20]
        for head, wd in zip(["기대치", "대상", "성공", "검사행", "위반행"], w):
            doc.cell(wd, 6, head, border=1)
        doc.ln()
        for r in ge["results"]:
            for val, wd in zip([r["기대치"][:52], str(r["대상"])[:18],
                                "PASS" if r["성공"] else "FAIL",
                                str(r["검사행"]), str(r["위반행"])], w):
                doc.cell(wd, 6, val, border=1)
            doc.ln()

    # 차트 페이지
    charts = sorted((out_dir / "charts").glob("*.png"))
    titles = {"01": "전국 추이", "02": "증감률(MoM/YoY)", "03": "시도별 순위",
              "04": "시군구 Top 15", "05": "시도×월 히트맵", "06": "점유율 Treemap",
              "07": "12개월 증감률"}
    for img in charts:
        doc.add_page()
        h2(titles.get(img.name[:2], img.stem))
        doc.image(str(img), w=178)

    doc.add_page()
    h2("시도별 최근 12개월 증감")
    doc.set_font("KR", size=9)
    for _, r in agg["region_change"].iterrows():
        chg = "" if pd.isna(r["증감률(%)"]) else f"{r['증감률(%)']:+.1f}%"
        doc.cell(0, 5.6, f"{r['지역']:<4}  {r['최신값']:>10,.0f}호   (12개월 전 대비 {chg})",
                 new_x="LMARGIN", new_y="NEXT")

    p = out_dir / "analysis_report.pdf"
    doc.output(str(p))
    log(f"PDF 보고서 → {p.name} ({p.stat().st_size/1024:.0f} KB, {doc.pages_count}쪽)")
    return p


# ════════════════════════════════════════════════════════════════════════
# [7-c] 종합 HTML 보고서
# ════════════════════════════════════════════════════════════════════════
def export_html(divs: dict, agg: dict, ge: dict | None, meta: dict,
                links: dict, out_dir: Path) -> Path:
    nat, my = agg["national"], agg["momyoy"]
    latest = nat.iloc[-1]
    mom, yoy = my.iloc[-1]["MoM(%)"], my.iloc[-1]["YoY(%)"]

    def kpi(label, val, sub=""):
        return (f'<div class="kpi"><div class="l">{label}</div>'
                f'<div class="v">{val}</div><div class="s">{sub}</div></div>')

    ge_html = ""
    if ge:
        rows = "".join(
            f"<tr><td>{r['기대치']}</td><td>{r['대상']}</td>"
            f"<td class='{'ok' if r['성공'] else 'no'}'>{'PASS' if r['성공'] else 'FAIL'}</td>"
            f"<td>{r['검사행']}</td><td>{r['위반행']}</td><td>{r['위반율(%)']}</td></tr>"
            for r in ge["results"])
        ge_html = (f"<h2>2. 데이터 품질 검증 — Great Expectations "
                   f"({ge['passed']}/{ge['total']} 통과)</h2>"
                   f"<table><tr><th>기대치</th><th>대상</th><th>결과</th>"
                   f"<th>검사행</th><th>위반행</th><th>위반율(%)</th></tr>{rows}</table>")

    link_html = "".join(
        f'<a class="lk" href="{v}" target="_blank">{k}</a>'
        for k, v in links.items() if v)

    chart_html = "".join(f'<div class="card">{d}</div>' for d in divs.values())

    html = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">
<title>미분양 주택현황 종합 분석 보고서</title>
<script src="https://cdn.jsdelivr.net/npm/plotly.js-dist-min@2.32.0/plotly.min.js"></script>
<style>
 body{{font-family:'IBM Plex Sans KR','Malgun Gothic','Noto Sans CJK KR',sans-serif;
      max-width:1220px;margin:2rem auto;padding:0 1.2rem;color:{INK};line-height:1.6}}
 h1{{border-bottom:3px solid {RISK};padding-bottom:.5rem;letter-spacing:-.02em}}
 h2{{margin-top:2.2rem;border-left:4px solid {RISK};padding-left:.6rem;font-size:1.15rem}}
 .meta{{color:#8A94A8;font-size:.85rem;font-family:monospace}}
 .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:.8rem;margin:1.2rem 0}}
 .kpi{{border:1px solid #DDE3EC;border-radius:10px;padding:.9rem 1.1rem;background:#fff}}
 .kpi .l{{font-size:.75rem;color:#8A94A8}}.kpi .v{{font-size:1.5rem;font-weight:700}}
 .kpi .s{{font-size:.78rem;color:#3D4C68}}
 .card{{border:1px solid #DDE3EC;border-radius:10px;margin:1rem 0;padding:.4rem;background:#fff}}
 table{{border-collapse:collapse;width:100%;font-size:.83rem;background:#fff}}
 td,th{{border:1px solid #DDE3EC;padding:.38rem .6rem}}th{{background:#F4F6F9}}
 td.ok{{color:{GOOD};font-weight:700}}td.no{{color:{RISK};font-weight:700}}
 .lk{{display:inline-block;margin:.2rem .4rem .2rem 0;padding:.45rem .9rem;border:1px solid #DDE3EC;
     border-radius:8px;text-decoration:none;color:{INK};font-size:.85rem;background:#fff}}
 .lk:hover{{border-color:{ACCENT};color:{ACCENT}}}
</style></head><body>
<h1>미분양 주택현황 종합 분석 보고서</h1>
<p class="meta">원본: {meta['file']} · {meta['rows']:,}행 · 생성: {meta['now']} ·
엔진: Polars {pl.__version__} + DuckDB {duckdb.__version__} · 시각화: Plotly
{' · <b style="color:#E8590C">합성 샘플 데이터</b>' if meta['is_sample'] else ''}</p>
<div class="kpis">
{kpi("최신월 전국 미분양", f"{latest['전국']:,.0f}호", latest['기간'])}
{kpi("전월 대비(MoM)", f"{mom:+.1f}%" if pd.notna(mom) else "—")}
{kpi("전년동월 대비(YoY)", f"{yoy:+.1f}%" if pd.notna(yoy) else "—")}
{kpi("분석 범위", f"{len(nat)}개월", f"{nat['기간'].iloc[0]} ~ {latest['기간']}")}
</div>
<h2>0. 연계 리포트</h2><p>{link_html or '(생성된 연계 리포트 없음)'}</p>
<h2>1. 시각화 (Plotly 인터랙티브)</h2>{chart_html}
{ge_html}
<p class="meta" style="margin-top:2.5rem">본 보고서는 analyze.py 파이프라인이 자동 생성했습니다 —
Polars 적재 → DuckDB 집계 → Great Expectations 검증 → Sweetviz / ydata-profiling → Plotly.</p>
</body></html>"""
    p = out_dir / "analysis_report.html"
    p.write_text(html, encoding="utf-8")
    log(f"종합 HTML 보고서 → {p.name} ({p.stat().st_size/1024:.0f} KB)")
    return p


# ════════════════════════════════════════════════════════════════════════
# 메인 오케스트레이션 — 단계별 예외 격리
# ════════════════════════════════════════════════════════════════════════
def main() -> int:
    ap = argparse.ArgumentParser(description="미분양 주택현황 자동 분석 파이프라인")
    ap.add_argument("csv", nargs="?", help="분석할 CSV 경로 (생략 시 자동 탐색/샘플 생성)")
    ap.add_argument("--out", default="out", help="출력 폴더 (기본: out)")
    ap.add_argument("--skip", default="", help="건너뛸 단계: sweetviz,profile,ge,pdf,excel,html,png")
    args = ap.parse_args()
    skip = {s.strip() for s in args.skip.split(",") if s.strip()}
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    print("═" * 68)
    print(" 미분양 주택현황 자동 분석 파이프라인")
    print("═" * 68)

    timings, failed = {}, []

    def step(name: str, fn, *a, optional=True, **kw):
        """단계 실행기 — 개별 실패가 전체를 멈추지 않도록 격리."""
        section(name)
        t0 = time.perf_counter()
        try:
            r = fn(*a, **kw)
            timings[name] = time.perf_counter() - t0
            return r
        except Exception as e:
            timings[name] = time.perf_counter() - t0
            failed.append(name)
            log(f"❌ 실패: {type(e).__name__}: {e}")
            traceback.print_exc(limit=2)
            if not optional:
                raise
            return None

    # [1~2] 데이터 확보 + 적재
    csv_path, is_sample = resolve_csv(args.csv, out_dir)
    loaded = step("① Polars 적재 · 전처리", load_polars, csv_path, optional=False)
    df, enc = loaded
    pdf = df.to_pandas()
    meta = {"file": csv_path.name, "rows": df.height,
            "regions": df["지역"].n_unique(), "is_sample": is_sample,
            "now": datetime.now().strftime("%Y-%m-%d %H:%M")}

    # [3] DuckDB
    agg = step("② DuckDB 고속 집계", duckdb_analysis, df, optional=False)

    # [4] Great Expectations
    ge = None if "ge" in skip else step("③ Great Expectations 품질 검증", ge_validate, pdf, out_dir)

    # [5] 프로파일링
    sv_p = None if "sweetviz" in skip else step("④ Sweetviz 자동 리포트", run_sweetviz, pdf, out_dir)
    yp_p = None if "profile" in skip else step("⑤ ydata-profiling 자동 리포트", run_profiling, pdf, out_dir)

    # [6] Plotly
    figs = step("⑥ Plotly 시각화 7종", build_figures, agg, optional=False)
    divs = export_figures(figs, out_dir, do_png="png" not in skip)

    # [7] 내보내기
    if "excel" not in skip:
        step("⑦ Excel 내보내기", export_excel, pdf, agg, ge, out_dir)
    if "pdf" not in skip:
        step("⑧ PDF 분석 보고서", export_pdf, pdf, agg, ge, out_dir, meta)
    if "html" not in skip:
        links = {"Sweetviz 리포트": sv_p and sv_p.name,
                 "ydata-profiling 리포트": yp_p and yp_p.name,
                 "GE 검증 JSON": ge and "ge_validation.json",
                 "PDF 보고서": (out_dir / "analysis_report.pdf").exists() and "analysis_report.pdf"}
        step("⑨ 종합 HTML 보고서", export_html, divs, agg, ge, meta, links, out_dir)

    # [8] 산출물 README 자동 작성
    def write_readme():
        files = sorted(p for p in out_dir.rglob("*") if p.is_file())
        desc = {
            "analysis_report.html": "종합 분석 보고서 (Plotly 인터랙티브)",
            "analysis_report.pdf": "PDF 분석 보고서",
            "analysis.xlsx": "Excel 통합 문서 (정제데이터·기술통계·피벗·증감률·GE검증)",
            "sweetviz_report.html": "Sweetviz 자동 프로파일링 리포트",
            "profiling_report.html": "ydata-profiling 자동 프로파일링 리포트",
            "ge_validation.json": "Great Expectations 검증 결과 (기계 판독용)",
            "sample_unsold_housing.csv": "합성 샘플 데이터 (실데이터 부재 시 생성)",
            "NanumGothic.ttf": "PDF용 한글 폰트 (자동 다운로드)",
        }
        lines = [
            "# 분석 산출물 안내 (자동 생성)", "",
            f"- 원본: `{meta['file']}`" + (" — **합성 샘플**" if meta["is_sample"] else ""),
            f"- 생성 시각: {meta['now']}  ·  행 수: {meta['rows']:,}  ·  시도: {meta['regions']}개",
            f"- 엔진: Polars {pl.__version__} · DuckDB {duckdb.__version__} · Plotly {__import__('plotly').__version__}",
            "", "## 파일 목록", "",
            "| 파일 | 설명 | 크기 |", "|---|---|---|",
        ]
        for f in files:
            rel = f.relative_to(out_dir)
            d = desc.get(f.name, "차트 PNG" if f.suffix == ".png" else "")
            lines.append(f"| `{rel}` | {d} | {f.stat().st_size/1024:,.0f} KB |")
        lines += ["", "## 단계별 소요 시간", ""]
        lines += [f"- {'❌' if k in failed else '✓'} {k}: {v:.2f}s" for k, v in timings.items()]
        (out_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")
        log(f"산출물 README → README.md ({len(files)}개 파일 색인)")
    step("⑩ 산출물 README 자동 작성", write_readme)

    # 요약
    section("완료 요약")
    for k, v in timings.items():
        mark = "❌" if k in failed else "✓"
        log(f"{mark} {k:<28} {v:7.2f}s")
    log(f"출력 폴더: {out_dir.resolve()}")
    if failed:
        log(f"⚠ 실패한 선택 단계: {', '.join(failed)} — 나머지 산출물은 정상 생성되었습니다.")
    return 0 if not failed else 2


if __name__ == "__main__":
    sys.exit(main())
