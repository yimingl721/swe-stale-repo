#!/usr/bin/env bash
set -euo pipefail
: "${MODEL_REVISION:?Set the exact 40-character Hugging Face commit SHA}"
: "${TENSOR_PARALLEL_SIZE:?Set the number of GPUs for this model}"
[[ "$MODEL_REVISION" =~ ^[0-9a-f]{40}$ ]] || { echo 'MODEL_REVISION must be a commit SHA' >&2; exit 1; }
[[ "$TENSOR_PARALLEL_SIZE" =~ ^[1-9][0-9]*$ ]] || { echo 'Invalid GPU count' >&2; exit 1; }
model='Qwen/Qwen3-Coder-30B-A3B-Instruct'
# Parser names vary by vLLM version. The current documented parser is qwen3_xml;
# older releases expose qwen3_coder. Record the chosen version/parser before freezing.
help_text="$(vllm serve --help=all)"
parser="${TOOL_CALL_PARSER:-qwen3_xml}"
if [[ "$help_text" != *"$parser"* ]]; then
  echo "Parser $parser is not advertised by installed vLLM. Set TOOL_CALL_PARSER to a supported Qwen3-Coder parser." >&2
  exit 1
fi
vllm --version
echo "model=$model revision=$MODEL_REVISION parser=$parser TP=$TENSOR_PARALLEL_SIZE max_model_len=${MAX_MODEL_LEN:-32768}"
# Loopback binding: an SSH tunnel can connect a remote controller without exposing inference publicly.
# Server installation and GPU sizing are intentionally left to the actual cluster environment.
exec vllm serve "${MODEL_PATH:-$model}" \
  --revision "$MODEL_REVISION" \
  --tokenizer-revision "$MODEL_REVISION" \
  --served-model-name "$model" \
  --host 127.0.0.1 --port "${PORT:-8000}" \
  --dtype bfloat16 \
  --tensor-parallel-size "$TENSOR_PARALLEL_SIZE" \
  --max-model-len "${MAX_MODEL_LEN:-32768}" \
  --max-num-seqs 1 \
  --moe-backend "${MOE_BACKEND:-auto}" \
  --seed 20261119 \
  --generation-config vllm \
  --no-enable-prefix-caching \
  --enable-auto-tool-choice --tool-call-parser "$parser"
