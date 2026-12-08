#!/usr/bin/env python3
"""공유 카드(og.png 1200×630)·아이콘 생성 — Pillow 만 사용."""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
A = ROOT / "assets"
A.mkdir(exist_ok=True)

FONTS = [
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf",
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]
INK = (22, 35, 59)
SOFT = (61, 76, 104)
MUT = (91, 103, 121)
PAPER = (244, 246, 249)
CARD = (255, 255, 255)
RISK = (232, 89, 12)
GOOD = (12, 166, 120)
ACCENT = (48, 86, 211)
LINE = (221, 227, 236)


def font(size: int):
    for path in FONTS:
        if pathlib.Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def og(path: pathlib.Path) -> None:
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # 상단 잉크 리본
    d.rectangle([0, 0, W, 96], fill=INK)
    d.text((56, 28), "미분양 주택현황 분석 스튜디오", font=font(30), fill=(255, 255, 255))
    d.text((56, 66), "UNSOLD HOUSING ANALYTICS STUDIO", font=font(15), fill=(159, 176, 206))
    d.text((W - 56, 40), "CSV → 10 TABS", font=font(20), fill=(232, 89, 12), anchor="ra")

    d.text((56, 142), "CSV 한 장이 곧", font=font(52), fill=INK)
    d.text((56, 206), "원장(元帳)이 됩니다", font=font(52), fill=INK)
    # 옅은 격자 — 종이 원장 느낌
    for gx in range(0, W, 60):
        d.line([(gx, 96), (gx, H)], fill=(235, 239, 245), width=1)
    d.text((56, 288), "정제 · 품질검증 · 기술통계 · EDA · 시계열 · 지역 · 지도 · SQL · 인사이트",
           font=font(22), fill=SOFT)
    d.text((56, 322), "브라우저에서만 계산하고, 데이터는 어디로도 보내지 않습니다",
           font=font(22), fill=MUT)

    # KPI 카드 4개
    cards = [("10", "분석 탭", ACCENT), ("14", "시각화", RISK), ("8", "품질 기대치", GOOD), ("0", "서버 전송", INK)]
    x = 56
    for value, label, color in cards:
        box = (x, 384, x + 254, 512)
        d.rounded_rectangle(box, radius=14, fill=CARD, outline=LINE, width=2)
        d.rectangle([x, 384, x + 6, 512], fill=color)
        d.text((x + 26, 404), value, font=font(46), fill=color)
        d.text((x + 26, 468), label, font=font(19), fill=MUT)
        x += 272


    d.text((56, 578), "합성 샘플 내장 · CSV 없이 30초 체험", font=font(18), fill=GOOD)
    img.save(path, "PNG", optimize=True)


def icons() -> None:
    for size, name in ((180, "apple-touch-icon.png"), (32, "favicon-32.png")):
        img = Image.new("RGB", (size, size), INK)
        d = ImageDraw.Draw(img)
        inset = max(3, size // 10)
        d.line([(size * .18, size * .52), (size * .5, size * .28), (size * .82, size * .52)],
               fill=(246, 248, 252), width=max(2, size // 16))
        d.rectangle([size * .3, size * .5, size * .7, size * .8], outline=(246, 248, 252), width=max(2, size // 18))
        d.rectangle([size * .44, size * .62, size * .56, size * .8], fill=RISK)
        d.rounded_rectangle([inset, inset, size - inset, size - inset], radius=size // 7,
                            outline=(255, 255, 255), width=1)
        img.save(A / name, "PNG", optimize=True)


if __name__ == "__main__":
    og(ROOT / "og.png")
    icons()
    print("og.png", (ROOT / "og.png").stat().st_size // 1024, "KB · icons ok")
