"""Import task candidates, keeping gold solutions outside agent snapshots."""
import json
from pathlib import Path
import re

from .util import command, dump, identifier, require, sha


def as_list(value):
    return json.loads(value) if isinstance(value, str) else value


def candidates(output, ids, revision, records=None):
    sha(revision)
    wanted = [x.strip() for x in Path(ids).read_text().splitlines() if x.strip() and not x.startswith("#")]
    require(wanted and len(wanted) == len(set(wanted)), "Provide unique instance IDs")
    if records:
        rows = [json.loads(x) for x in Path(records).read_text().splitlines() if x.strip()]
    else:
        try:
            from datasets import load_dataset
        except ImportError as exc:
            raise ValueError("Install the data extra: pip install -e '.[data]'") from exc
        rows = load_dataset("SWE-bench/SWE-bench_Verified", split="test", revision=revision)
    chosen = {r["instance_id"]: r for r in rows if r["instance_id"] in wanted}
    require(set(chosen) == set(wanted), "Some selected instance IDs were not found")
    output = Path(output).resolve()
    require(not output.exists(), "Candidate directory already exists")
    output.mkdir(parents=True)
    tasks = []
    for instance in wanted:
        identifier(instance)
        row = chosen[instance]
        sha(row["base_commit"])
        require(re.fullmatch(r"[\w.-]+/[\w.-]+", row["repo"]), "Invalid GitHub repository")
        private = output / "private" / instance
        private.mkdir(parents=True)
        for field, name in (("patch", "reference.patch"), ("test_patch", "acceptance.patch")):
            (private / name).write_text(row[field])
        dump(private / "benchmark_record.json", dict(row))
        source_paths = sorted(set(re.findall(r"^\+\+\+ b/(.+)$", row["patch"], re.MULTILINE)))
        # These are CANDIDATES only. Benchmark test labels may need conversion to pytest node IDs.
        tasks.append({"id": instance, "repo": row["repo"], "base_commit": row["base_commit"],
                      "dataset": "SWE-bench/SWE-bench_Verified", "dataset_revision": revision,
                      "benchmark_instance": instance,
                      "repo_dir": "repos/" + row["repo"].replace("/", "__") + ".git",
                      "image": "REPLACE_WITH_PREBUILT_DEPENDENCY_IMAGE", "phase": "main", "approved": False,
                      "problem_statement": row["problem_statement"], "source_paths": source_paths,
                      "treatment": {"kind": "synthetic", "mechanism": "REPLACE", "evidence": "REPLACE",
                                    "relevance": "REPLACE", "reviewer": "REPLACE",
                                    "files": [{"path": "CONTRIBUTING.md", "current": "REPLACE_CURRENT",
                                               "stale": "REPLACE_STALE"}]},
                      "scoring": {"reference_patch": "private/%s/reference.patch" % instance,
                                  "acceptance_patch": "private/%s/acceptance.patch" % instance,
                                  "acceptance_tests": as_list(row["FAIL_TO_PASS"]),
                                  "regression_tests": as_list(row["PASS_TO_PASS"]),
                                  "python": "python", "timeout_seconds": 180}})
    dump(output / "tasks.json", {"schema_version": 1, "dataset": "SWE-bench/SWE-bench_Verified",
                                 "dataset_revision": revision, "tasks": tasks})
    return {"tasks": len(tasks), "manifest": str(output / "tasks.json"),
            "note": "Candidates are unapproved. Review docs, test labels, allowlists, dependencies, and provenance."}


def prepare_repos(path):
    # This preparation command can operate on unapproved candidates; no model sees these clones.
    data = json.loads(Path(path).read_text())
    base = Path(path).resolve().parent
    visited = set()
    for task in data["tasks"]:
        repo = task["repo"]
        require(re.fullmatch(r"[\w.-]+/[\w.-]+", repo), "Invalid repository")
        destination = (base / task["repo_dir"]).resolve()
        if str(destination) not in visited:
            require(not destination.exists(), "Refusing to modify an existing repository clone: " + str(destination))
            destination.parent.mkdir(parents=True, exist_ok=True)
            command(["git", "clone", "--mirror", "https://github.com/" + repo + ".git", str(destination)], timeout=600)
            visited.add(str(destination))
        command(["git", "-C", str(destination), "cat-file", "-e", sha(task["base_commit"]) + "^{commit}"])
