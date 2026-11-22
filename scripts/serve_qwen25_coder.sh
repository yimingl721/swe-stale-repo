#!/usr/bin/env bash
set -euo pipefail

: "${MODEL_REVISION:?Set the exact 40-character Hugging Face commit SHA}"
: "${TENSOR_PARALLEL_SIZE:?Set the number of GPUs}"
[[ "$MODEL_REVISION" =~ ^[0-9a-f]{40}$ ]] || { echo 'Invalid MODEL_REVISION' >&2; exit 1; }
[[ "$TENSOR_PARALLEL_SIZE" =~ ^[1-9][0-9]*$ ]] || { echo 'Invalid TENSOR_PARALLEL_SIZE' >&2; exit 1; }

model='Qwen/Qwen2.5-Coder-32B-Instruct'
vllm --version
echo "model=$model revision=$MODEL_REVISION parser=hermes TP=$TENSOR_PARALLEL_SIZE max_model_len=${MAX_MODEL_LEN:-32768}"
exec vllm serve "${MODEL_PATH:-$model}" \
  --revision "$MODEL_REVISION" \
  --tokenizer-revision "$MODEL_REVISION" \
  --served-model-name "$model" \
  --host 127.0.0.1 --port "${PORT:-18767}" \
  --dtype bfloat16 \
  --tensor-parallel-size "$TENSOR_PARALLEL_SIZE" \
  --max-model-len "${MAX_MODEL_LEN:-32768}" \
  --max-num-seqs 1 \
  --seed 20261119 \
  --generation-config vllm \
  --no-enable-prefix-caching \
  --enable-auto-tool-choice --tool-call-parser hermes
