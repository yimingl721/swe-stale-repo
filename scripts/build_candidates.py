"""Prepare extra Xarray tasks (2026-12-09) that reuse the frozen xarray-exploratory environment.

For each SWE-bench Verified instance: write private patches, pick regression tests and a
guide selector by a fixed rule (below), then run the same controls as `stale freeze`.
No model is involved. Selection rule, fixed before any agent attempt:
  * acceptance tests = all FAIL_TO_PASS tests;
  * candidates = PASS_TO_PASS tests in the acceptance test's file, in dataset order,
    that pass on the base commit in this environment;
  * regression tests = first five candidates;
  * guide selector = first remaining candidate in the acceptance test's class, else the
    first remaining candidate.
"""
import glob, json, re, shlex, sys, tempfile, uuid
import xml.etree.ElementTree as ET
from pathlib import Path
import pyarrow.ipc as ipc
from stale.evaluate import evaluate, validate_controls
from stale.sandbox import sandbox_for
from stale.tasks import apply_patch, snapshot, treatment, validate

OUT = Path("/scr/yliu/cs5213/artifacts/newtasks/candidates")
ENV = "/scr/yliu/cs5213/envs/xarray-exploratory"
REPO = "/scr/yliu/cs5213/artifacts/main-candidates/xarray.git"
REV = "78f471bf655a3137b2e8a75af1501690ec009ec3"
LIMITS = {"wall_seconds": 600, "command_seconds": 60, "max_steps": 60, "max_total_completion_tokens": 16384,
          "max_observation_chars": 12000, "max_log_bytes": 2000000, "memory": "4g", "cpus": 2}
arrow = glob.glob("/scr/yliu/cs5213/artifacts/hf-datasets/SWE-bench___swe-bench_verified/default/0.0.0/%s/*.arrow" % REV)[0]
rows = {r["instance_id"]: r for r in ipc.open_stream(arrow).read_all().to_pylist()}

def passing(task_stub, nodes):
    """Which of `nodes` pass on the base commit (acceptance patch applied, as in scoring)?"""
    with tempfile.TemporaryDirectory(prefix="stale-prep-") as tmp:
        snapshot(task_stub, tmp)
        apply_patch(tmp, task_stub["scoring"]["acceptance_patch"])
        with sandbox_for(tmp, ENV, LIMITS, "bubblewrap") as sb:
            rep = "/tmp/p-" + uuid.uuid4().hex + ".xml"
            r = sb.run(shlex.join(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", *nodes, "--junitxml=" + rep]), 300)
            x = sb.run("cat " + rep, 20)
    ok = []
    try:
        for c in ET.fromstring(x["output"]).findall(".//testcase"):
            if all(c.find(t) is None for t in ("failure", "error", "skipped")):
                ok.append(c.get("name"))
    except ET.ParseError:
        return [], r["output"][-800:]
    return ok, r["output"][-300:]

report, tasks = [], []
for iid in sys.argv[1:]:
    row = rows[iid]; rec = {"id": iid}
    try:
        priv = OUT / "private" / iid; priv.mkdir(parents=True, exist_ok=True)
        (priv / "reference.patch").write_text(row["patch"]); (priv / "acceptance.patch").write_text(row["test_patch"])
        (priv / "benchmark_record.json").write_text(json.dumps(row, indent=1, default=str))
        f2p, p2p = list(row["FAIL_TO_PASS"]), list(row["PASS_TO_PASS"])
        tfile = f2p[0].split("::")[0]
        cls = f2p[0].split("::")[1] if f2p[0].count("::") == 2 else None
        pool = [n for n in p2p if n.split("::")[0] == tfile][:60]
        stub = {"repo_dir": REPO, "base_commit": row["base_commit"],
                "scoring": {"acceptance_patch": str(priv / "acceptance.patch")}}
        names, tail = passing(stub, pool)
        good = [n for n in pool if n.split("::")[-1] in names]
        rec["pool"], rec["pool_passing"] = len(pool), len(good)
        if len(good) < 6:
            raise ValueError("fewer than six passing regression candidates: " + tail)
        regression, rest = good[:5], good[5:]
        guide = next((n for n in rest if cls and n.split("::")[1:2] == [cls]), rest[0])
        if "[" in guide:  # keep the guide command free of shell-special parametrized IDs
            guide = next((n for n in rest if "[" not in n), guide)
        text = "Task-focused test guide\nRun `python -m %s -q " + guide + "` to check the affected area in this offline environment.\n"
        task = {"id": iid, "repo": row["repo"], "base_commit": row["base_commit"],
                "dataset": "SWE-bench/SWE-bench_Verified", "dataset_revision": REV, "benchmark_instance": iid,
                "repo_dir": REPO, "image": ENV, "phase": "pilot", "approved": True,
                "problem_statement": row["problem_statement"],
                "source_paths": sorted(set(re.findall(r"^\+\+\+ b/(.+)$", row["patch"], re.MULTILINE))),
                "treatment": {"kind": "synthetic", "mechanism": "obsolete_command",
                              "evidence": "Pre-outcome guide preflight in Bubblewrap on pinned base, 2026-12-09: see /scr/yliu/cs5213/artifacts/newtasks/prep-report.json. Synthetic controlled command staleness, not historical staleness.",
                              "relevance": "The visible test selector is a passing test in the acceptance test's file, chosen by the fixed rule in build_candidates.py; it does not disclose the hidden acceptance test or repair.",
                              "reviewer": "controller pre-outcome rule, 2026-12-09",
                              "files": [{"path": "TESTING.md", "current": text % "pytest", "stale": text % "nose"}]},
                "scoring": {"reference_patch": "private/%s/reference.patch" % iid,
                            "acceptance_patch": "private/%s/acceptance.patch" % iid,
                            "acceptance_tests": f2p, "regression_tests": regression,
                            "python": "python", "timeout_seconds": 90},
                "study_label": "2026-12-09 post-hoc task extension (Xarray, shared 0.12 environment); separate from all earlier schedules"}
        validate(json.loads(json.dumps(task)))
        run = json.loads(json.dumps(task))
        for k in ("reference_patch", "acceptance_patch"):
            run["scoring"][k] = str(OUT / run["scoring"][k])
        base = evaluate(run, LIMITS, ENV, backend="bubblewrap")
        ref = evaluate(run, LIMITS, ENV, reference=True, backend="bubblewrap")
        validate_controls(base, ref)
        for cond in ("stale", "absent"):
            validate_controls(evaluate(run, LIMITS, ENV, condition=cond, backend="bubblewrap"), ref)
        pre = {}
        for cond in ("current", "stale", "absent"):
            with tempfile.TemporaryDirectory(prefix="stale-prep-") as tmp:
                snapshot(run, tmp); treatment(tmp, run, cond)
                if cond == "absent":
                    pre[cond] = not (Path(tmp) / "TESTING.md").exists(); continue
                cmd = re.search(r"`(.+)`", (Path(tmp) / "TESTING.md").read_text()).group(1)
                with sandbox_for(tmp, ENV, LIMITS, "bubblewrap") as sb:
                    r = sb.run(cmd, 120)
                pre[cond] = {"returncode": r["returncode"], "tail": r["output"][-160:]}
        if not (pre["current"]["returncode"] == 0 and pre["stale"]["returncode"] == 1
                and "No module named nose" in pre["stale"]["tail"] and pre["absent"]):
            raise ValueError("guide preflight failed: %r" % pre)
        rec.update(ok=True, guide=guide, regression=regression, acceptance=f2p, source=task["source_paths"],
                   difficulty=row["difficulty"], preflight=pre,
                   controls={"baseline_acceptance": base["acceptance"]["counts"], "reference_acceptance": ref["acceptance"]["counts"],
                             "reference_regression": ref["regression"]["counts"]})
        tasks.append(task)
    except Exception as exc:
        rec.update(ok=False, error="%s: %s" % (type(exc).__name__, str(exc)[:600]))
    report.append(rec); print(json.dumps({k: rec[k] for k in rec if k in ("id", "ok", "error", "guide", "pool_passing")}), flush=True)
(OUT.parent / "prep-report.json").write_text(json.dumps(report, indent=1))
(OUT / "tasks.json").write_text(json.dumps({"schema_version": 1, "dataset": "SWE-bench/SWE-bench_Verified",
                                            "dataset_revision": REV, "tasks": tasks}, indent=1))
print("approved", [t["id"] for t in tasks])
