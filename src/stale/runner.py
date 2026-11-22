"""Sequential, resumable collection without silently rerunning completed attempts."""
import datetime
import json
from pathlib import Path
import shutil
import tempfile
import time

from .agent import run_agent
from .evaluate import evaluate, scored_success
from .model import Client
from .protocol import read_lock
from .sandbox import sandbox_for
from .tasks import snapshot, transfer_source, tree_hashes, treatment
from .util import canonical, digest, dump, load, require


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def run_attempt(record, row, lock, directory):
    directory.mkdir()  # Existing partial attempts are not silently overwritten.
    task = record["task"]
    config = lock["config"]
    started = time.monotonic()
    result = {**row, "repo": task["repo"], "phase": lock["phase"], "started_at": utc(),
              "protocol_sha256": lock["protocol_sha256"], "success": None,
              "status": "infrastructure_error"}
    log_path = directory / "trace.jsonl"
    with log_path.open("x") as logfile:
        def log(kind, value):
            logfile.write(json.dumps({"at": utc(), "event": kind, **value}, ensure_ascii=False) + "\n")
            logfile.flush()

        try:
            with tempfile.TemporaryDirectory(prefix="stale-agent-") as temporary:
                root = Path(temporary)
                snapshot(task, root)
                require(tree_hashes(root) == record["base_tree"], "Base tree differs from frozen snapshot")
                treatment(root, task, row["condition"])
                before = tree_hashes(root)
                require(before == record["variant_trees"][row["condition"]], "Treatment differs from frozen snapshot")
                log("treatment", {"condition": row["condition"], "tree": before})
                with sandbox_for(root, task["image"], config["limits"], config.get("sandbox_backend", "docker")) as sandbox:
                    agent = run_agent(Client(config["model"]), sandbox, problem_text(task, row["condition"], config),
                                      config, row["seed"], log)
                # Sandbox stopped before inspecting any agent-owned files/background processes.
                result.update(agent)
                try:
                    after = tree_hashes(root)
                    saved = directory / "candidate_source"
                    saved.mkdir()
                    transfer_source(root, saved, task["source_paths"])
                except (ValueError, OSError, RuntimeError) as exc:
                    # An invalid agent-created file/link is an agent outcome, not a rerunnable infrastructure error.
                    result.update(status="scored", success=False, candidate_error=str(exc))
                    log("invalid_candidate", {"message": str(exc)})
                    raise InvalidCandidate from exc
                changes = [p for p in sorted(set(before) | set(after)) if before.get(p) != after.get(p)]
                result["changed_paths"] = changes
                result["outside_source_allowlist"] = [p for p in changes if p not in task["source_paths"]]
                # "outside allowlist" is NOT automatically classified as unnecessary.
                dump(directory / "candidate_tree.json", after)
                dump(directory / "source_inventory.json", {p: (saved / p).exists() for p in task["source_paths"]})
                scores = evaluate(task, config["limits"], task["image"], candidate=saved,
                                  backend=config.get("sandbox_backend", "docker"))
                dump(directory / "scoring.json", scores)
                if agent["termination"] in ("service_error", "usage_unavailable"):
                    result["status"] = "infrastructure_error"
                else:
                    result["status"] = "scored"
                    result["success"] = scored_success(scores, record["controls"], agent["termination"])
                log("scored", {"success": result["success"], "status": result["status"]})
        except InvalidCandidate:
            pass
        except Exception as exc:
            result["error"] = "%s: %s" % (type(exc).__name__, exc)
            log("harness_error", {"message": result["error"]})
    result["finished_at"] = utc()
    result["total_seconds"] = time.monotonic() - started
    result["trace_sha256"] = digest(log_path.read_bytes())
    dump(directory / "result.json", result)
    return result


GUIDE_PREFIX = "\n\nRepository documentation file `{path}`:\n\n```\n{text}```\n"


def problem_text(task, condition, config):
    """Issue prompt; optionally append the condition's guide text so exposure is guaranteed."""
    text = task["problem_statement"]
    if config.get("guide_in_prompt", False) and condition != "absent":
        for item in task["treatment"]["files"]:
            if "symlink" not in item:
                text += GUIDE_PREFIX.format(path=item["path"], text=item[condition])
    return text


class InvalidCandidate(Exception):
    pass


def collect(lock_path, output, max_attempts=None):
    lock = read_lock(lock_path)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    saved_lock = output / "protocol.json"
    if saved_lock.exists():
        require(load(saved_lock) == lock, "Output directory belongs to another protocol")
    else:
        dump(saved_lock, lock)
    # Exclusive collector guard prevents simultaneous collectors on the same schedule.
    guard = output / ".collecting"
    with guard.open("x"):
        pass
    completed = 0
    try:
        records = {r["task"]["id"]: r for r in lock["tasks"]}
        for row in lock["plan"]:
            folder = output / row["attempt_id"]
            if folder.exists():
                require((folder / "result.json").exists(),
                        "Incomplete attempt retained at %s; adjudicate interruption before continuing" % folder)
                previous = load(folder / "result.json")
                require(previous["protocol_sha256"] == lock["protocol_sha256"], "Attempt protocol mismatch")
                require(previous["trace_sha256"] == digest((folder / "trace.jsonl").read_bytes()), "Trace modified")
                continue
            if max_attempts is not None and completed >= max_attempts:
                break
            print("Running", row["attempt_id"], flush=True)
            result = run_attempt(records[row["task_id"]], row, lock, folder)
            print(result["status"], result.get("termination"), "success=", result["success"], flush=True)
            completed += 1
            # Stop after an infrastructure error. Preserve it for explicit adjudication, never retry automatically.
            if result["status"] != "scored":
                break
    finally:
        guard.unlink()
