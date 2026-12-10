#!/usr/bin/env bash
# usage: queue.sh <qwen|devstral> <gpu> <port> <waitfile> <waitpattern> <tag> <schedule ids...>
# Waits for a line in a log, serves the model on one GPU, runs task-extension schedules.
set -uo pipefail
m=$1; gpu=$2; port=$3; waitfile=$4; waitpat=$5; tag=$6; shift 6
project=/scr/yliu/cs5213; n=$project/artifacts/newtasks; stale=$project/envs/controller/bin/stale
export TMPDIR=$project/artifacts/tmp
cd $project/swe-stale-repo
until grep -qE "$waitpat" "$waitfile" 2>/dev/null; do sleep 60; done
echo "start $tag $(date)"; sleep 45
if [ $m = qwen ]; then serve=serve_qwen.sh; mp=$project/artifacts/models/qwen3-coder-30b-a3b-instruct; rev=b2cff646eb4bb1d68355c01b18ae02e7cf42d120; base=$project/artifacts/exposure/qwen-exposure.json
else serve=serve_devstral.sh; mp=$project/artifacts/models/devstral-small-2507; rev=bd165ab26cebbcc2eea2c4ecbfc07f3ac42b3c39; base=$project/artifacts/exposure/devstral-exposure.json; fi
up=0
for try in 1 2 3 4 5 6 7 8 9 10 11 12; do
  (
    export PATH=$project/envs/vllm/bin:$PATH LD_LIBRARY_PATH=$project/envs/vllm/lib
    export HF_HOME=$project/artifacts/hf-home VLLM_CACHE_ROOT=$project/artifacts/vllm-cache
    export TORCHINDUCTOR_CACHE_DIR=$project/artifacts/torchinductor TRITON_CACHE_DIR=$project/artifacts/triton
    export XDG_CACHE_HOME=$project/artifacts/xdg VLLM_USE_FLASHINFER_SAMPLER=0
    export TENSOR_PARALLEL_SIZE=1 MAX_MODEL_LEN=32768 CUDA_VISIBLE_DEVICES=$gpu
    export MODEL_PATH=$mp MODEL_REVISION=$rev PORT=$port
    [ $m = qwen ] && export MOE_BACKEND=triton
    exec setsid bash scripts/$serve >> $n/$tag-server.log 2>&1
  ) &
  server=$!
  for i in $(seq 1 120); do curl -sf http://127.0.0.1:$port/v1/models >/dev/null && { up=1; break; }; kill -0 $server 2>/dev/null || break; sleep 15; done
  [ $up = 1 ] && break
  echo "server start failed (try $try) $(date); retry in 5 min"; kill -- -$server 2>/dev/null; sleep 300
done
[ $up = 1 ] || { echo "QUEUE $tag FAILED"; exit 1; }
for b in "$@"; do
  d=$n/$m/n$b; mkdir -p $d
  python3 - "$b" "$d" "$base" "$port" "$gpu" "$m" <<'PY'
import json,sys
b,d,base,port,gpu,m=sys.argv[1:]
c=json.load(open(base))
c["seed"]=20261220+int(b)
c["model"]["base_url"]="http://127.0.0.1:%s/v1"%port
c["model"]["deployment_record"]+=" TASK EXTENSION 2026-12-09: same settings, served on GPU %s (TP=1), loopback port %s."%(gpu,port)
c["study_label"]="Post-hoc six-task Xarray extension 2026-12-09, guide in prompt, %s, schedule %s of 5; separate from all earlier schedules"%(m,b)
json.dump(c,open(d+"/config.json","w"),indent=2)
PY
  $stale probe --config $d/config.json > $d/probe.json 2>$d/probe.err || echo "probe rc $?"
  $stale freeze --tasks $n/candidates/tasks.json --config $d/config.json --phase pilot --output $d/lock.json && \
  $stale run --lock $d/lock.json --output $d/runs && \
  $stale summarize --runs $d/runs --output $d/analysis
  echo "BATCH $b rc $? $(date)"
done
kill -- -$server 2>/dev/null || kill $server
echo "QUEUE $tag DONE $(date)"
