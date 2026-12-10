#!/usr/bin/env bash
set -euo pipefail
project=/scr/yliu/cs5213
a=$project/artifacts/exposure
stale=$project/envs/controller/bin/stale
export TMPDIR=$project/artifacts/tmp
cd $project/swe-stale-repo
until curl -sf http://127.0.0.1:18768/v1/models >/dev/null; do sleep 15; done
$stale probe --config $a/devstral-exposure.json > $a/devstral-probe.json
$stale freeze --tasks $project/artifacts/exploratory/candidates/tasks.json --config $a/devstral-exposure.json --phase pilot --output $a/devstral-exposure.lock.json
$stale run --lock $a/devstral-exposure.lock.json --output $a/devstral-runs
$stale summarize --runs $a/devstral-runs --output $a/devstral-analysis
echo "EXPOSURE devstral DONE"
