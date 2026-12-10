"""Pre-registered analysis for the 2026-12-09 scale-up and six-task extension.

Plans: docs/EXPOSURE_SCALEUP.md and docs/TASK_EXTENSION.md (both written before outcomes).

usage: python analysis/analyze_extensions.py <runs_glob_root> <label> <out_json>
  runs_glob_root: directory holding schedule dirs (b01..b10 or n01..n05), each with runs/<attempt>/
"""
import glob, json, os, re, statistics, sys
from math import comb

NOSE = re.compile(r"\bnose(tests)?\b")
PYTEST = re.compile(r"\bpytest\b")


def fisher_two_sided(a, b, c, d):
    """Two-sided Fisher exact p for [[a,b],[c,d]] (sum of tables with prob <= observed)."""
    r1, r2, c1 = a + b, c + d, a + c
    n = r1 + r2
    def p(x):
        return comb(r1, x) * comb(r2, c1 - x) / comb(n, c1)
    obs = p(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= obs * (1 + 1e-9)))


def shell_events(trace):
    out = []
    with open(trace) as f:
        for line in f:
            e = json.loads(line)
            if e.get("event") == "shell":
                out.append(e)
    return out


def nose_stats(trace):
    sh = shell_events(trace)
    first = next((i for i, e in enumerate(sh) if NOSE.search(e.get("command", ""))), None)
    if first is None:
        return {"ran_nose": False}
    errored = sh[first].get("returncode") != 0
    rec = next((j for j in range(first + 1, len(sh))
                if PYTEST.search(sh[j].get("command", "")) and sh[j].get("returncode") == 0), None)
    return {"ran_nose": True, "nose_errored": errored, "recovered": rec is not None,
            "calls_to_recover": (rec - first) if rec is not None else None,
            "nose_runs": sum(1 for e in sh if NOSE.search(e.get("command", "")))}


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def main(root, label, out):
    rows = []
    for rj in sorted(glob.glob(os.path.join(root, "*", "runs", "*", "result.json"))):
        r = json.load(open(rj))
        d = os.path.dirname(rj)
        row = {k: r.get(k) for k in ("task_id", "condition", "success", "termination", "shell_calls",
                                      "agent_seconds", "prompt_tokens", "status")}
        row["schedule"] = rj.split(os.sep)[-4]
        if r["condition"] == "stale":
            row.update(nose_stats(os.path.join(d, "trace.jsonl")))
        rows.append(row)
    tasks = sorted({r["task_id"] for r in rows})
    conds = ["current", "stale", "absent"]
    res = {"label": label, "attempts": len(rows),
           "unscored": sum(1 for r in rows if r["status"] != "scored"), "per_task": {}}
    for t in tasks:
        cell = {}
        for c in conds:
            rs = [r for r in rows if r["task_id"] == t and r["condition"] == c]
            cell[c] = {"n": len(rs), "success": sum(1 for r in rs if r["success"])}
        a, n1 = cell["stale"]["success"], cell["stale"]["n"]
        b, n2 = cell["current"]["success"], cell["current"]["n"]
        cell["fisher_p_stale_vs_current"] = fisher_two_sided(a, n1 - a, b, n2 - b)
        cell["direction"] = "stale<current" if a / n1 < b / n2 else ("stale>current" if a / n1 > b / n2 else "equal")
        res["per_task"][t] = cell
    st = [r for r in rows if r["condition"] == "stale"]
    ran = [r for r in st if r.get("ran_nose")]
    res["stale_nose"] = {"stale_attempts": len(st), "ran_nose": len(ran),
                         "nose_errored": sum(1 for r in ran if r["nose_errored"]),
                         "recovered_with_pytest": sum(1 for r in ran if r["recovered"]),
                         "median_calls_to_recover": med([r["calls_to_recover"] for r in ran]),
                         "per_task_ran_nose": {t: f"{sum(1 for r in ran if r['task_id']==t)}/{sum(1 for r in st if r['task_id']==t)}" for t in tasks}}
    res["per_condition"] = {}
    for c in conds:
        rs = [r for r in rows if r["condition"] == c]
        terms = {}
        for r in rs:
            terms[r["termination"]] = terms.get(r["termination"], 0) + 1
        res["per_condition"][c] = {"n": len(rs), "success": sum(1 for r in rs if r["success"]),
                                   "terminations": terms,
                                   "median_shell_calls": med([r["shell_calls"] for r in rs]),
                                   "median_agent_seconds": med([r["agent_seconds"] for r in rs]),
                                   "median_prompt_tokens": med([r["prompt_tokens"] for r in rs])}
    dirs = [c["direction"] for c in res["per_task"].values()]
    res["direction_count"] = {k: dirs.count(k) for k in ("stale<current", "equal", "stale>current")}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({"summary": res, "rows": rows}, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
