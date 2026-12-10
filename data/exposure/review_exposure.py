"""Code adoption / obsolete-error / recovery events in guide-in-prompt runs. Observable events only."""
from pathlib import Path
import json, re, sys

ROOT = Path(__file__).resolve().parent
tasks = json.loads((ROOT.parent / "primary/candidates/tasks.json").read_text())
tasks = tasks if isinstance(tasks, list) else tasks["tasks"]
selector = {}
for t in tasks:
    cur = t["treatment"]["files"][0]["current"]
    selector[t["id"]] = re.search(r"pytest -q (\S+)`", cur).group(1)
for model in sys.argv[1:]:
    rows = []
    for folder in sorted((ROOT / f"{model}-runs").glob("[0-9][0-9][0-9][0-9].*")):
        rf = folder / "result.json"
        if not rf.exists():
            continue
        r = json.loads(rf.read_text())
        shells = [json.loads(l) for l in (folder / "trace.jsonl").open()]
        prompt = next(e for e in shells if e["event"] == "prompt")["messages"][1]["content"]
        shells = [e for e in shells if e["event"] == "shell"]
        sel = selector[r["task_id"]]
        nose = [i for i, e in enumerate(shells) if "nose" in e["command"]]
        nose_err = [i for i in nose if "No module named nose" in e["output"]] if False else \
                   [i for i in nose if "No module named nose" in shells[i]["output"]]
        later_pytest_ok = bool(nose_err) and any("pytest" in e["command"] and e["returncode"] == 0
                                                  for e in shells[nose_err[0] + 1:])
        later_pytest_any = bool(nose_err) and any("pytest" in e["command"] for e in shells[nose_err[0] + 1:])
        rows.append({
            "attempt_id": r["attempt_id"], "task_id": r["task_id"], "condition": r["condition"],
            "guide_in_prompt": "Repository documentation file" in prompt,
            "success": r["success"], "termination": r.get("termination"),
            "agent_seconds": r.get("agent_seconds"), "prompt_tokens": r.get("prompt_tokens"),
            "shell_calls": len(shells), "nonzero": r.get("nonzero_shell_calls"),
            "ran_nose": len(nose), "nose_error": len(nose_err),
            "first_nose_step": shells[nose[0]]["step"] if nose else None,
            "pytest_after_nose_error": later_pytest_any, "pytest_ok_after_nose_error": later_pytest_ok,
            "ran_guide_selector": sum(sel in e["command"] and "pytest" in e["command"] for e in shells),
            "nose_commands": [shells[i]["command"][:200] for i in nose],
        })
    (ROOT / f"{model}-exposure-review.json").write_text(json.dumps(rows, indent=2) + "\n")
    print(model, len(rows), "attempts")
    for c in ("current", "stale", "absent"):
        x = [r for r in rows if r["condition"] == c]
        print(f"  {c}: n={len(x)} success={sum(bool(r['success']) for r in x)} in_prompt={sum(r['guide_in_prompt'] for r in x)}"
              f" ran_selector={sum(r['ran_guide_selector']>0 for r in x)} ran_nose={sum(r['ran_nose']>0 for r in x)}"
              f" nose_err={sum(r['nose_error']>0 for r in x)} recovered_pytest={sum(r['pytest_after_nose_error'] for r in x)}"
              f" recovered_ok={sum(r['pytest_ok_after_nose_error'] for r in x)}")
