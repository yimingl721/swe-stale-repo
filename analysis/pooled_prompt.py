"""Post-hoc descriptive pooling (2026-12-10, for the R6 paper): the first guide-in-prompt runs
(2 per cell) and the scale-up (20 per cell) share every setting, so on the three original tasks
we also report them together (22 per cell). Not part of either pre-written plan."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from analyze_extensions import fisher_two_sided, nose_stats
A = "/scr/yliu/cs5213/artifacts"
out = {}
for m in ("qwen", "devstral"):
    files = glob.glob(f"{A}/exposure/{m}-runs/*/result.json") + glob.glob(f"{A}/exposure-scaleup/{m}/b*/runs/*/result.json")
    cells, nose = {}, {"stale": 0, "ran": 0, "rec": 0}
    for rj in files:
        r = json.load(open(rj)); k = (r["task_id"], r["condition"])
        c = cells.setdefault(k, [0, 0]); c[0] += bool(r["success"]); c[1] += 1
        if r["condition"] == "stale":
            ns = nose_stats(os.path.join(os.path.dirname(rj), "trace.jsonl"))
            nose["stale"] += 1; nose["ran"] += ns["ran_nose"]; nose["rec"] += ns.get("recovered", False)
    res = {}
    for t in sorted({k[0] for k in cells}):
        s, n1 = cells[(t, "stale")]; cu, n2 = cells[(t, "current")]; ab, n3 = cells[(t, "absent")]
        res[t] = {"current": f"{cu}/{n2}", "stale": f"{s}/{n1}", "absent": f"{ab}/{n3}", "p": round(fisher_two_sided(s, n1 - s, cu, n2 - cu), 3)}
    out[m] = {"tasks": res, "nose": nose, "attempts": len(files)}
json.dump(out, open(f"{A}/analysis-1210/pooled-prompt.json", "w"), indent=1)
print(json.dumps(out, indent=1))
