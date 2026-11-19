"""Descriptive summaries: task-level pairing, missingness, and manual trace coding."""
import csv
from pathlib import Path
import statistics

from .tasks import CONDITIONS
from .util import digest, dump, load, require


def median(values):
    values = [x for x in values if isinstance(x, (float, int))]
    return statistics.median(values) if values else None


def summarize(folder, output):
    folder, output = Path(folder), Path(output)
    require(not output.exists(), "Use a new analysis directory; retain earlier derived results")
    output.mkdir(parents=True)
    lock = load(folder / "protocol.json")
    rows = []
    for plan in lock["plan"]:
        path = folder / plan["attempt_id"] / "result.json"
        if not path.exists():
            rows.append({**plan, "status": "not_run", "success": None})
            continue
        result = load(path)
        require(result["protocol_sha256"] == lock["protocol_sha256"], "Mixed protocols")
        require(all(result[k] == plan[k] for k in plan), "Attempt identity mismatch")
        require(digest((path.parent / "trace.jsonl").read_bytes()) == result["trace_sha256"], "Trace changed")
        rows.append(result)
    fields = ["attempt_id", "task_id", "condition", "repetition", "status", "success", "termination",
              "agent_seconds", "prompt_tokens", "completion_tokens", "cached_prompt_tokens", "nonzero_shell_calls"]
    with (output / "attempts.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    conditions = {}
    for condition in CONDITIONS:
        group = [x for x in rows if x["condition"] == condition]
        scored = [x for x in group if x["status"] == "scored"]
        conditions[condition] = {"scheduled": len(group), "scored": len(scored),
                                 "successes": sum(x["success"] is True for x in scored),
                                 "infrastructure_errors": sum(x["status"] == "infrastructure_error" for x in group),
                                 "not_run": sum(x["status"] == "not_run" for x in group)}
        for metric in ("agent_seconds", "prompt_tokens", "completion_tokens", "nonzero_shell_calls"):
            conditions[condition]["median_" + metric] = median([x.get(metric) for x in scored])
            conditions[condition]["missing_" + metric] = sum(x.get(metric) is None for x in scored)
    # A pair is eligible only if ALL repetitions for both conditions were scored.
    pairs = []
    tasks = {x["task_id"] for x in rows}
    for a, b in (("stale", "current"), ("stale", "absent"), ("current", "absent")):
        differences = []
        for task in sorted(tasks):
            ga = [x for x in rows if x["task_id"] == task and x["condition"] == a and x["status"] == "scored"]
            gb = [x for x in rows if x["task_id"] == task and x["condition"] == b and x["status"] == "scored"]
            if len(ga) == len(gb) == lock["config"]["repetitions"]:
                differences.append((sum(x["success"] for x in ga) - sum(x["success"] for x in gb)) / len(ga))
        pairs.append({"comparison": a + "-" + b, "complete_paired_tasks": len(differences),
                      "mean_success_difference_pp": 100 * statistics.mean(differences) if differences else None,
                      "task_differences": differences})
    summary = {"phase": lock["phase"], "protocol_sha256": lock["protocol_sha256"],
               "conditions": conditions, "paired": pairs,
               "note": "Descriptive only. No automatic documentation-causation or unnecessary-edit labels."}
    dump(output / "summary.json", summary)
    with (output / "trace_review.csv").open("w", newline="") as f:
        fields = ["attempt_id", "reviewer", "passage_read_event", "adoption_event", "error_event", "recovery_event",
                  "category", "mechanism", "unnecessary_edits", "notes"]
        writer = csv.DictWriter(f, fields)
        writer.writeheader()
        writer.writerows({"attempt_id": x["attempt_id"]} for x in rows if x["status"] == "scored")
    return summary
