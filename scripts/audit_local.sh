#!/usr/bin/env bash
# 로컬 정적 서버 + design-17 감사 (한 번의 호출로 실행)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PORT="${1:-8161}"
OUT="${2:-$ROOT/reports/d17}"
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$ROOT" >/dev/null 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null || true' EXIT
for _ in $(seq 1 40); do curl -sS -o /dev/null "http://127.0.0.1:$PORT/index.html" && break; sleep 0.25; done
python3 /workspace/scripts/design_17_audit.py "http://127.0.0.1:$PORT/index.html" --out-dir "$OUT" --shots --fail-on-gate
