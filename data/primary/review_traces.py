"""Extract concrete trace events for manual RQ2 review; no causal labels inferred."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"
rows = []
for folder in sorted(RUNS.glob("[0-9][0-9][0-9][0-9].*")):
    result_file = folder / "result.json"
    if not result_file.exists():
        continue
    result = json.loads(result_file.read_text())
    events = [json.loads(line) for line in (folder / "trace.jsonl").open()]
    candidate_events = []
    for event in events:
        if event["event"] != "shell":
            continue
        command = event["command"]
        output = event["output"]
        if any(token in command or token in output for token in
               ("TESTING.md", "Task-focused test guide", "python -m nose", "No module named nose")):
            candidate_events.append({"step": event["step"], "command": command,
                                     "returncode": event["returncode"],
                                     "output_excerpt": output[:500]})
    rows.append({
        "attempt_id": result["attempt_id"], "task_id": result["task_id"],
        "condition": result["condition"], "repetition": result["repetition"],
        "success": result["success"], "status": result["status"],
        "termination": result.get("termination"),
        "agent_seconds": result.get("agent_seconds"),
        "prompt_tokens": result.get("prompt_tokens"),
        "completion_tokens": result.get("completion_tokens"),
        "nonzero_shell_calls": result.get("nonzero_shell_calls"),
        "changed_paths": result.get("changed_paths"),
        "outside_source_allowlist": result.get("outside_source_allowlist"),
        "guide_related_events_for_review": candidate_events,
    })
(ROOT / "trace-review-evidence.json").write_text(json.dumps(rows, indent=2) + "\n")
print(len(rows), "completed attempts;", sum(len(x["guide_related_events_for_review"]) for x in rows),
      "candidate guide events")
