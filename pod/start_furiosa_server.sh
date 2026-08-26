#!/usr/bin/env bash
set -euo pipefail

set -a
if [[ -f .env ]]; then
  source .env
fi
set +a

MODEL="${FURIOSA_SERVE_MODEL:-furiosa-ai/Qwen3-32B-FP8}"
DEVICE="${FURIOSA_DEVICES:-npu:0}"
PORT="${FURIOSA_PORT:-8000}"

echo "Furiosa-LLM 서버를 시작합니다."
echo "모델: ${MODEL}"
echo "장치: ${DEVICE}"
echo "주소: http://0.0.0.0:${PORT}"

furiosa-llm serve "${MODEL}" \
  --devices "${DEVICE}" \
  --host 0.0.0.0 \
  --port "${PORT}"
