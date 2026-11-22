"""Precollection configuration and auditable task-level randomized schedules."""
import json
from pathlib import Path
import platform
import random
import re
import tempfile
import urllib.parse

from .evaluate import evaluate, validate_controls
from .model import Client, SYSTEM, TOOLS, parse_message, shell_arguments
from .sandbox import environment_id, image_id
from .tasks import CONDITIONS, manifest, snapshot, tree_hashes, treatment
from .util import canonical, code_fingerprint, command, digest, dump, load, require, sha


def validate_config(config):
    require(config["schema_version"] == 1, "Unsupported config schema")
    require(config.get("sandbox_backend", "docker") in ("docker", "bubblewrap"), "Unknown sandbox backend")
    model, limits = config["model"], config["limits"]
    require(model["model"] in {
        "Qwen/Qwen3-Coder-30B-A3B-Instruct",
        "Qwen/Qwen2.5-Coder-32B-Instruct",
        "mistralai/Devstral-Small-2507",
    }, "Model must be a declared coding checkpoint")
    tool_format = model.get("tool_call_format", "native")
    require(tool_format in {"native", "bare_json_fallback"}, "Unknown tool-call format")
    require(tool_format == "native" or model["model"] == "Qwen/Qwen2.5-Coder-32B-Instruct",
            "Bare JSON fallback is only declared for Qwen2.5-Coder-32B-Instruct")
    sha(model["revision"])
    parsed = urllib.parse.urlparse(model["base_url"])
    require(parsed.scheme in ("http", "https") and parsed.hostname and not parsed.username
            and not parsed.password and not parsed.query and not parsed.fragment, "Invalid model endpoint")
    require(model["deployment_record"].strip() and "REPLACE" not in model["deployment_record"],
            "Record inference version, GPU, precision, context and parser")
    require(model["vllm_version"].strip() and "REPLACE" not in model["vllm_version"], "Record actual vLLM version")
    require(0 <= model["temperature"] <= 2 and 0 < model["top_p"] <= 1, "Invalid sampling parameters")
    require(isinstance(model["top_k"], int) and model["top_k"] > 0 and model["repetition_penalty"] > 0,
            "Invalid top_k/repetition penalty")
    for key in ("wall_seconds", "command_seconds", "max_steps", "max_total_completion_tokens",
                "max_observation_chars", "cpus", "max_log_bytes"):
        require(isinstance(limits[key], (int, float)) and limits[key] > 0, "Invalid limit: " + key)
    for key in ("max_steps", "max_total_completion_tokens", "max_observation_chars", "max_log_bytes"):
        require(isinstance(limits[key], int), key + " must be an integer")
    require(isinstance(model["max_completion_tokens"], int) and model["max_completion_tokens"] > 0,
            "Invalid max_completion_tokens")
    require(model["max_completion_tokens"] <= limits["max_total_completion_tokens"], "Invalid completion budgets")
    require(re.fullmatch(r"[1-9][0-9]*[mMgG]", limits["memory"]) is not None, "Invalid container memory limit")
    require(isinstance(config.get("guide_in_prompt", False), bool), "guide_in_prompt must be a boolean")
    require(config["repetitions"] == 2, "Protocol specifies two repetitions")
    require(isinstance(config["seed"], int) and 0 <= config["seed"] < 2**30, "Invalid schedule seed")


def schedule(tasks, repetitions, seed):
    rng = random.Random(seed)
    order = list(tasks)
    rng.shuffle(order)
    plan = []
    for task in order:
        pairs = [(c, r) for c in CONDITIONS for r in range(1, repetitions + 1)]
        rng.shuffle(pairs)
        # Same starting sampling seed in matched condition/repetition pairs.
        seeds = {r: rng.randrange(2**30) for r in range(1, repetitions + 1)}
        for condition, repetition in pairs:
            plan.append({"task_id": task["id"], "condition": condition, "repetition": repetition,
                         "seed": seeds[repetition]})
    for i, row in enumerate(plan, 1):
        row["attempt_id"] = "%04d.%s.%s.r%d" % (i, row["task_id"], row["condition"], row["repetition"])
    return plan


def probe(model):
    client = Client(model)
    models = client.request("/models")
    require(model["model"] in [x["id"] for x in models["data"]], "Configured model is not served")
    response = client.chat([
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": "Call the shell tool once with command printf probe. Do not answer in prose."}
    ], 0, 128, 60)
    message, _ = parse_message(response, model.get("tool_call_format") == "bare_json_fallback")
    require(len(message.get("tool_calls", [])) == 1, "Tool-call probe failed")
    shell_arguments(message["tool_calls"][0])  # Probe NEVER executes model-provided commands on host.
    return {"models": models, "tool_probe_response": response}


def freeze(manifest_path, config_path, output, phase):
    output = Path(output)
    require(not output.exists(), "Refusing to replace an existing protocol lock")
    config = load(config_path)
    validate_config(config)
    tasks = [t for t in manifest(manifest_path) if t["phase"] == phase]
    require(tasks, "No tasks for phase " + phase)
    require(all(t["approved"] for t in tasks), "Every selected treatment must be reviewed and approved")
    if phase == "main":
        require(len(tasks) in (12, 18) and len({t["repo"] for t in tasks}) == 3,
                "Main study must use 12 or 18 tasks across three repositories")
        counts = [sum(t["repo"] == repo for t in tasks) for repo in {t["repo"] for t in tasks}]
        require(len(set(counts)) == 1, "Use equal task counts per repository")
        for task in tasks:
            require(task.get("dataset") == "SWE-bench/SWE-bench_Verified", "Main tasks need dataset provenance")
            sha(task["dataset_revision"])
            require(task.get("benchmark_instance") == task["id"], "Record the original benchmark instance ID")
    server = probe(config["model"])
    output.parent.mkdir(parents=True, exist_ok=True)
    validation_folder = output.with_suffix(".validation")
    validation_folder.mkdir()  # Keep failed preflight logs; retry with a new protocol name.
    backend = config.get("sandbox_backend", "docker")
    records = []
    for task in tasks:
        print("Validating controls:", task["id"], flush=True)
        pinned_image = image_id(task["image"]) if backend == "docker" else task["image"]
        task["image"] = pinned_image
        if backend == "bubblewrap":
            task["environment_sha256"] = environment_id(pinned_image)
        controls = {"baseline": evaluate(task, config["limits"], pinned_image, backend=backend),
                    "reference": evaluate(task, config["limits"], pinned_image, reference=True, backend=backend)}
        for condition in ("stale", "absent"):
            controls[condition + "_baseline"] = evaluate(task, config["limits"], pinned_image,
                                                          condition=condition, backend=backend)
        dump(validation_folder / (task["id"] + ".json"), controls)
        validate_controls(controls["baseline"], controls["reference"])
        for condition in ("stale", "absent"):
            validate_controls(controls[condition + "_baseline"], controls["reference"])
        with tempfile.TemporaryDirectory() as root:
            snapshot(task, root)
            base = tree_hashes(root)
            variants = {}
            for condition in CONDITIONS:
                treatment(root, task, condition)
                variants[condition] = tree_hashes(root)
        artifacts = {key: digest(Path(task["scoring"][key]).read_bytes())
                     for key in ("acceptance_patch", "reference_patch")}
        records.append({"task": task, "base_tree": base, "variant_trees": variants,
                        "artifacts": artifacts, "controls": controls})
    runtime = (command(["docker", "version", "--format", "{{.Server.Version}}"])["stdout"].strip()
               if backend == "docker" else command(["bwrap", "--version"])["stdout"].strip())
    payload = {"schema_version": 1, "phase": phase, "config": config,
               "harness": code_fingerprint(), "prompt": SYSTEM, "tools": TOOLS,
               "host": {"platform": platform.platform(), "python": platform.python_version(),
                        "sandbox_backend": backend, "sandbox_runtime": runtime},
               "server_probe": server, "tasks": records,
               "plan": schedule(tasks, config["repetitions"], config["seed"])}
    payload["protocol_sha256"] = digest(canonical(payload).encode())
    # Exclusive create prevents accidental overwrite of a precollection record.
    with output.open("x") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    return payload


def read_lock(path):
    lock = load(path)
    expected = lock.pop("protocol_sha256")
    require(digest(canonical(lock).encode()) == expected, "Protocol lock was modified")
    lock["protocol_sha256"] = expected
    require(lock["harness"] == code_fingerprint(), "Harness changed after freeze; create a new calibration/protocol")
    validate_config(lock["config"])
    for record in lock["tasks"]:
        if lock["config"].get("sandbox_backend", "docker") == "bubblewrap":
            require(record["task"]["environment_sha256"] == environment_id(record["task"]["image"]),
                    "Frozen local task environment changed")
        for key, checksum in record["artifacts"].items():
            require(digest(Path(record["task"]["scoring"][key]).read_bytes()) == checksum,
                    "Frozen scoring artifact changed: " + key)
    return lock
