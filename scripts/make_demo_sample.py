#!/usr/bin/env python3
"""보고·시연용 합성 샘플 — 실제 미분양 통계의 '모양'을 닮게 만든다.

analyze.py 의 make_sample_csv 는 드리프트가 누적돼 3년이면 값이 3배가 된다(구조 시험용).
화면·보고서 스크린샷과 데모에는 그럴듯한 곡선이 필요하므로, 여기서는
전국 합계가 완만히 오르고 꺾이는 경로를 정해 두고 시도 점유율로 나눈다.

  · 2023-01 → 2024-06 : 상승 (65,000 → 76,500)
  · 2024-06 → 2025-12 : 하락 (76,500 → 58,000)
  · 시도별 점유율 고정 + 월별 잡음 ±3%, 시군구는 시도 값을 나눠 가짐

산출물: data/sample_unsold_housing.csv (UTF-8 BOM, 지역·세부지역·기간·값 + 시도 합계행)
"""
from __future__ import annotations

import csv
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parents[1]

# 시도별 점유율(합 1.0) — 실제 통계의 대략적 순위를 따르되 값은 합성
SHARE = {
    "경기": 0.22, "서울": 0.11, "인천": 0.09, "부산": 0.08, "대구": 0.09,
    "광주": 0.05, "대전": 0.05, "울산": 0.03, "세종": 0.01, "강원": 0.04,
    "충북": 0.05, "충남": 0.06, "전북": 0.05, "전남": 0.04, "경북": 0.06,
    "경남": 0.09, "제주": 0.02,
}

SUBS = {
    "경기": ["평택시", "안성시", "이천시", "용인시", "화성시"],
    "서울": ["강남구", "노원구", "종로구"],
    "인천": ["연수구", "서구", "미추홀구"],
    "부산": ["해운대구", "사상구", "기장군"],
    "대구": ["달서구", "수성구", "북구"],
    "광주": ["광산구", "북구"],
    "대전": ["유성구", "서구"],
    "울산": ["남구", "울주군"],
    "세종": ["세종시"],
    "강원": ["원주시", "속초시"],
    "충북": ["청주시", "음성군"],
    "충남": ["아산시", "천안시"],
    "전북": ["군산시", "전주시"],
    "전남": ["광양시", "무안군"],
    "경북": ["포항시", "경주시", "구미시"],
    "경남": ["창원시", "거제시", "김해시"],
    "제주": ["제주시", "서귀포시"],
}


def national_path(months: int = 36) -> list[int]:
    """전국 월별 미분양 호수 — 완만한 상승 뒤 하락."""
    start, peak, end = 65_000, 76_500, 58_000
    peak_at = 17  # 2024-06
    out = []
    for i in range(months):
        if i <= peak_at:
            t = i / peak_at
            v = start + (peak - start) * (t ** 0.85)
        else:
            t = (i - peak_at) / (months - 1 - peak_at)
            v = peak - (peak - end) * (t ** 1.15)
        out.append(v)
    return out


def build(path: pathlib.Path, months: int = 36, seed: int = 20261208) -> pathlib.Path:
    rng = random.Random(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    path_nat = national_path(months)
    share_sum = sum(SHARE.values())
    rows = []
    for i, total in enumerate(path_nat):
        year, month = 2023 + i // 12, i % 12 + 1
        period = f"{year}-{month:02d}-01"
        for region, share in SHARE.items():
            noise = 1 + rng.gauss(0, 0.02)
            region_total = total * (share / share_sum) * noise
            subs = SUBS[region]
            weights = [rng.uniform(0.5, 1.5) for _ in subs]
            wsum = sum(weights)
            parts = [region_total * w / wsum for w in weights]
            parts = [int(round(p)) for p in parts]
            rows.append([region, "계", period, int(round(region_total))])
            for sub, value in zip(subs, parts):
                rows.append([region, sub, period, max(0, value)])

    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["지역", "세부지역", "기간", "값"])
        w.writerows(rows)
    return path


if __name__ == "__main__":
    out = build(ROOT / "data" / "sample_unsold_housing.csv")
    n = sum(1 for _ in open(out, encoding="utf-8-sig")) - 1
    print(f"{out} · {n:,}행 · 17개 시도 · 36개월")
