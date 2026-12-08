# ═══════════════════════════════════════════════════════════════════
#  미분양 주택현황 분석 스튜디오 — Docker 이미지
#  기동 시: ① analyze.py 파이프라인 실행 → ② 웹 서버(8080) 기동
#  CSV는 ./data 에 마운트 (없으면 합성 샘플로 자동 진행)
# ═══════════════════════════════════════════════════════════════════
FROM python:3.12-slim

# 한글 폰트 — PDF 보고서·kaleido 차트 렌더에 필요
RUN apt-get update \
 && apt-get install -y --no-install-recommends fonts-nanum \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 의존성 레이어 (캐시 활용을 위해 소스보다 먼저)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 앱 소스 (화면은 vendor/ 의 라이브러리를 함께 쓴다)
COPY analyze.py index.html og.png manifest.webmanifest robots.txt sitemap.xml ./
COPY vendor ./vendor
COPY assets ./assets
COPY data ./data

# data: 입력 CSV 마운트 지점 / out: 산출물
RUN mkdir -p data out
VOLUME ["/app/data", "/app/out"]

EXPOSE 8080

# CSV_PATH 환경변수로 특정 파일 지정 가능 (기본: data/*.csv 자동 탐색)
# 파이프라인 일부 실패(exit 2)해도 웹 서버는 기동한다.
CMD ["sh", "-c", "python analyze.py ${CSV_PATH:-} --out out; python -m http.server 8080 --directory ."]
