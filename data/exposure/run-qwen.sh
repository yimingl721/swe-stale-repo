#!/usr/bin/env bash
set -euo pipefail
project=/scr/yliu/cs5213
a=$project/artifacts/exposure
stale=$project/envs/controller/bin/stale
export TMPDIR=$project/artifacts/tmp
cd $project/swe-stale-repo
until curl -sf http://127.0.0.1:18765/v1/models >/dev/null; do sleep 15; done
$stale probe --config $a/qwen-exposure.json > $a/qwen-probe.json
$stale freeze --tasks $project/artifacts/exploratory/candidates/tasks.json --config $a/qwen-exposure.json --phase pilot --output $a/qwen-exposure.lock.json
$stale run --lock $a/qwen-exposure.lock.json --output $a/qwen-runs
$stale summarize --runs $a/qwen-runs --output $a/qwen-analysis
echo "EXPOSURE qwen DONE"
