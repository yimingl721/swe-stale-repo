#!/usr/bin/env bash
set -eu
cd /scr/yliu/cs5213/swe-stale-repo
export PATH=/scr/yliu/cs5213/envs/vllm/bin:$PATH
export LD_LIBRARY_PATH=/scr/yliu/cs5213/envs/vllm/lib
export HF_HOME=/scr/yliu/cs5213/artifacts/hf-home
export VLLM_CACHE_ROOT=/scr/yliu/cs5213/artifacts/vllm-cache
export TORCHINDUCTOR_CACHE_DIR=/scr/yliu/cs5213/artifacts/torchinductor
export TRITON_CACHE_DIR=/scr/yliu/cs5213/artifacts/triton
export XDG_CACHE_HOME=/scr/yliu/cs5213/artifacts/xdg
export VLLM_USE_FLASHINFER_SAMPLER=0
export TENSOR_PARALLEL_SIZE=1
export MAX_MODEL_LEN=32768
export CUDA_VISIBLE_DEVICES=5
export MODEL_PATH=/scr/yliu/cs5213/artifacts/models/devstral-small-2507
export MODEL_REVISION=bd165ab26cebbcc2eea2c4ecbfc07f3ac42b3c39
export PORT=18768
exec bash scripts/serve_devstral.sh >> /scr/yliu/cs5213/artifacts/exposure/devstral-server.log 2>&1
