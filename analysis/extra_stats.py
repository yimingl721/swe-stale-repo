"""Descriptive follow-ups for the 2026-12-10 paper revision (all post-hoc).
1. Same-seed divergence across the three repository-only Qwen3 runs.
2. Failure breakdown by condition in the scale-up and task extension.
3. How many current attempts ran the guide's pytest selector.
"""
import glob, json, os, re, collections, statistics, sys
A = "/scr/yliu/cs5213/artifacts"

def shells(d):
    out = []
    for l in open(os.path.join(d, "trace.jsonl")):
        e = json.loads(l)
        if e.get("event") == "shell":
            out.append(e)
    return out

def attempts(root):
    res = {}
    for rj in glob.glob(os.path.join(root, "*", "result.json")):
        r = json.load(open(rj))
        res[(r["task_id"], r["condition"], r["repetition"])] = (r, os.path.dirname(rj))
    return res

# 1. same-seed divergence
runs = {"primary": attempts(f"{A}/exploratory/runs"), "gpu5": attempts(f"{A}/exploratory/gpu5-replication-runs"),
        "gpu4": attempts(f"{A}/exploratory/gpu4-replication-runs")}
out = {"same_seed": {}}
# Within a run, matched repetitions share the sampling seed across conditions, and the prompt is identical
# when the guide is only in the repository. Compare command sequences across conditions.
allf, pairs, seedmatch, ident = [], 0, 0, 0
for name, run in runs.items():
    for (t, c, r), (ra, da) in run.items():
        for c2 in ("stale", "absent"):
            if c != "current" and not (c == "stale" and c2 == "absent"):
                continue
            if c2 == c: continue
            rb, db = run[(t, c2, r)]
            pairs += 1; seedmatch += ra["seed"] == rb["seed"]
            ca = [e["command"] for e in shells(da)]; cb = [e["command"] for e in shells(db)]
            i = 0
            while i < min(len(ca), len(cb)) and ca[i] == cb[i]:
                i += 1
            if i == max(len(ca), len(cb)): ident += 1
            else: allf.append(i + 1)
out["same_seed"] = {"pairs": pairs, "same_seed": seedmatch, "identical_command_sequences": ident,
                    "first_differing_call_min": min(allf), "median": statistics.median(allf), "max": max(allf),
                    "differ_by_call_5": sum(1 for x in allf if x <= 5)}

# 2/3. failure breakdown and selector use
tasks = {}
for tj in [f"{A}/exploratory/candidates/tasks.json", f"{A}/newtasks/candidates/tasks.json"]:
    t = json.load(open(tj))
    for x in (t["tasks"] if isinstance(t, dict) else t):
        tasks[x["id"]] = x["treatment"]
def selector(tid):
    m = re.search(r"python -m pytest[^\n`]*?(\S+::\S+)", json.dumps(tasks[tid]))
    return m.group(1).rstrip('\\"`') if m else None
out["breakdown"] = {}
for label, root in [("scaleup-qwen", f"{A}/exposure-scaleup/qwen"), ("scaleup-devstral", f"{A}/exposure-scaleup/devstral"),
                    ("newtasks-qwen", f"{A}/newtasks/qwen"), ("newtasks-devstral", f"{A}/newtasks/devstral")]:
    cnt = collections.defaultdict(collections.Counter)
    for rj in glob.glob(os.path.join(root, "*", "runs", "*", "result.json")):
        r = json.load(open(rj)); d = os.path.dirname(rj)
        s = json.load(open(os.path.join(d, "scoring.json"))) if os.path.exists(os.path.join(d, "scoring.json")) else {}
        acc = s.get("acceptance", {}).get("returncode") == 0
        reg = s.get("regression", {}).get("returncode") == 0
        c = cnt[r["condition"]]
        c["n"] += 1
        c["success"] += bool(r["success"])
        c["tests_pass_any_ending"] += acc and reg
        c["normal_end_tests_fail"] += r["termination"] == "completed" and not (acc and reg)
        c["abnormal_end"] += r["termination"] != "completed"
        c["abnormal_end_tests_pass"] += r["termination"] != "completed" and acc and reg
        if r["condition"] == "current":
            sel = selector(r["task_id"])
            c["ran_guide_selector"] += any(sel and sel in e["command"] for e in shells(d))
    out["breakdown"][label] = {k: dict(v) for k, v in cnt.items()}
json.dump(out, open(f"{A}/analysis-1210/extra-stats.json", "w"), indent=1)
print(json.dumps(out, indent=1))
