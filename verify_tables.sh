#!/usr/bin/env bash
# Recompute the paper's success counts and trace-review counts from the recorded attempts.
# Needs only Python >= 3.9 (no GPU, no model, no network). Output goes to ./verify-output/.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/src"
OUT="$PWD/verify-output"; mkdir -p "$OUT"
count() { python3 - "$1" <<'PY'
import csv, sys, collections
ok, n = collections.Counter(), collections.Counter()
for r in csv.DictReader(open(sys.argv[1])):
    n[r["condition"]] += 1
    ok[r["condition"]] += r["success"] in ("True", "true", "1")
print("   " + "  ".join(f"{c} {ok[c]}/{n[c]}" for c in ("current", "stale", "absent")))
PY
}
run() { echo "== $1"; python3 -m stale summarize --runs "$2" --output "$OUT/$3" >/dev/null; count "$OUT/$3/attempts.csv"; }
run "Primary Qwen3 run (Table 8)"                 data/primary/runs                                   primary
run "Qwen3 replication, GPU 5 (Table 10)"      data/qwen-replication-gpu5/gpu5-replication-runs    qwen-gpu5
run "Qwen3 replication, GPU 4 (Table 10)"      data/qwen-replication-gpu4/gpu4-replication-runs    qwen-gpu4
run "Devstral extension (Table 10)"            data/devstral/exploratory-runs                      devstral
run "Guide in prompt, Qwen3 (Table 11)"        data/exposure/qwen-runs                             exposure-qwen
run "Guide in prompt, Devstral (Table 11)"     data/exposure/devstral-runs                         exposure-devstral
echo "== Trace review, guide in prompt: adoption / error / recovery (Sections 5.2, 5.4)"
python3 data/exposure/review_exposure.py qwen devstral
echo "== Trace review, primary run (Section 5.3): rewrites data/primary/trace-review-evidence.json"
python3 data/primary/review_traces.py
echo "== Guide in prompt: scale-up and six-task extension, separately (Sections 5.1, 5.2, 5.4; Tables 5-7)"
for x in "scaleup qwen" "scaleup devstral" "newtasks qwen" "newtasks devstral"; do set -- $x
python3 analysis/analyze_extensions.py "data/$1/$2" "$1-$2" "$OUT/$1-$2.json" | python3 -c '
import json,sys
s=json.load(sys.stdin); print("--", s["label"], s["attempts"], "attempts; tasks stale<current / equal / stale>current:", s["direction_count"])
for t,c in s["per_task"].items():
    print("   %-22s current %2d/%d  stale %2d/%d  absent %2d/%d  Fisher p %.3f" % (t, c["current"]["success"], c["current"]["n"], c["stale"]["success"], c["stale"]["n"], c["absent"]["success"], c["absent"]["n"], c["fisher_p_stale_vs_current"]))
n=s["stale_nose"]; print("   stale attempts that ran nose %d/%d, errored %d, recovered with pytest %d, median calls %s" % (n["ran_nose"], n["stale_attempts"], n["nose_errored"], n["recovered_with_pytest"], n["median_calls_to_recover"]))
pc=s["per_condition"]; print("   abnormal endings c/s/a: " + "/".join(str(pc[c]["n"]-pc[c]["terminations"].get("completed",0)) for c in ("current","stale","absent")))
'
done
echo "== Main table (Section 5.1, Table 4): first guide-in-prompt runs + scale-up, 22 attempts per cell"
python3 - <<'PY'
import glob, json, sys
sys.path.insert(0, "analysis")
from analyze_extensions import fisher_two_sided
for m in ("qwen", "devstral"):
    cells = {}
    for rj in glob.glob(f"data/exposure/{m}-runs/*/result.json") + glob.glob(f"data/scaleup/{m}/b*/runs/*/result.json"):
        r = json.load(open(rj)); c = cells.setdefault((r["task_id"], r["condition"]), [0, 0]); c[0] += bool(r["success"]); c[1] += 1
    for t in sorted({k[0] for k in cells}):
        cu, s, a = cells[(t, "current")], cells[(t, "stale")], cells[(t, "absent")]
        p = fisher_two_sided(s[0], s[1] - s[0], cu[0], cu[1] - cu[0])
        print(f"   {m:9s} {t:22s} current {cu[0]}/{cu[1]}  stale {s[0]}/{s[1]}  absent {a[0]}/{a[1]}  Fisher p {p:.2f}")
PY
echo "Done. Per-attempt tables are in $OUT/*/attempts.csv"
