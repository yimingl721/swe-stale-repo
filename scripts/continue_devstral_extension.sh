#!/usr/bin/env bash
set -euo pipefail

project=/scr/yliu/cs5213
repo="$project/swe-stale-repo"
artifacts="$project/artifacts/second-model-devstral"
stale="$project/envs/controller/bin/stale"
export TMPDIR="$project/artifacts/tmp"

cd "$repo"
while tmux has-session -t cs5213-devstral-calibration-v2 2>/dev/null; do
  sleep 30
done

"$stale" summarize --runs "$artifacts/real-calibration-v2-runs" \
  --output "$artifacts/real-calibration-v2-analysis"
"$project/envs/controller/bin/python" - "$artifacts" <<'PY'
import json
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
real = json.loads((root / "real-calibration-v2-analysis/summary.json").read_text())
synthetic = json.loads((root / "synthetic-calibration-analysis/summary.json").read_text())
assert sum(x["scored"] for x in real["conditions"].values()) == 6
assert sum(x["infrastructure_errors"] for x in real["conditions"].values()) == 0
assert sum(x["successes"] for x in synthetic["conditions"].values()) == 6
PY

"$stale" freeze \
  --tasks "$project/artifacts/exploratory/candidates/tasks.json" \
  --config "$artifacts/exploratory-config.json" \
  --phase pilot \
  --output "$artifacts/exploratory.lock.json"

"$stale" run --lock "$artifacts/exploratory.lock.json" \
  --output "$artifacts/exploratory-runs"
"$stale" summarize --runs "$artifacts/exploratory-runs" \
  --output "$artifacts/exploratory-analysis"

tmux kill-session -t cs5213-devstral-server 2>/dev/null || true
printf 'Devstral extension collected and summarized all scheduled attempts.\n'
