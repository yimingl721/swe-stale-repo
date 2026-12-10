#!/usr/bin/env bash
# usage: lane.sh <m> <gpu> <port> <tag> <waitpid|-> <resume_b|-> <schedule ids...>
# Second-lane runner added 2026-12-10 01:40: same per-schedule steps as queue.sh, against an already-running server.
# waitpid/resume_b: wait for an orphaned step of queue.sh (pid) to exit, then finish schedule resume_b (run if lock only, then summarize).
set -uo pipefail
m=$1; gpu=$2; port=$3; tag=$4; waitpid=$5; resume=$6; shift 6
project=/scr/yliu/cs5213; n=$project/artifacts/newtasks; stale=$project/envs/controller/bin/stale
export TMPDIR=$project/artifacts/tmp
cd $project/swe-stale-repo
[ $m = qwen ] && base=$project/artifacts/exposure/qwen-exposure.json || base=$project/artifacts/exposure/devstral-exposure.json
echo "start $tag $(date)"
if [ "$waitpid" != - ]; then
  while kill -0 $waitpid 2>/dev/null; do sleep 20; done
  d=$n/$m/n$resume
  if [ ! -d $d/runs ]; then [ -f $d/lock.json ] && $stale run --lock $d/lock.json --output $d/runs; fi
  $stale summarize --runs $d/runs --output $d/analysis
  echo "BATCH $resume rc $? $(date)"
fi
for b in "$@"; do
  d=$n/$m/n$b; mkdir -p $d
  python3 - "$b" "$d" "$base" "$port" "$gpu" "$m" <<'PY'
import json,sys
b,d,base,port,gpu,m=sys.argv[1:]
c=json.load(open(base))
c["seed"]=20261220+int(b)
c["model"]["base_url"]="http://127.0.0.1:%s/v1"%port
c["model"]["deployment_record"]+=" TASK EXTENSION 2026-12-09: same settings, served on GPU %s (TP=1), loopback port %s; two schedules share this server concurrently from 2026-12-10 01:40."%(gpu,port)
c["study_label"]="Post-hoc six-task Xarray extension 2026-12-09, guide in prompt, %s, schedule %s of 5; separate from all earlier schedules"%(m,b)
json.dump(c,open(d+"/config.json","w"),indent=2)
PY
  $stale probe --config $d/config.json > $d/probe.json 2>$d/probe.err || echo "probe rc $?"
  $stale freeze --tasks $n/candidates/tasks.json --config $d/config.json --phase pilot --output $d/lock.json && \
  $stale run --lock $d/lock.json --output $d/runs && \
  $stale summarize --runs $d/runs --output $d/analysis
  echo "BATCH $b rc $? $(date)"
done
echo "LANE $tag DONE $(date)"
