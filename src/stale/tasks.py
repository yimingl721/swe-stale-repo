"""Task validation, history-free snapshots, and narrowly scoped treatments."""
import io
import os
from pathlib import Path
import shutil
import subprocess
import tarfile

from .util import command, digest, relative_path, require, sha

CONDITIONS = ("current", "stale", "absent")


def validate(task):
    from .util import identifier
    identifier(task["id"])
    sha(task["base_commit"])
    require(task["phase"] in ("calibration", "pilot", "main"), "Invalid study phase")
    require(isinstance(task["approved"], bool), "approved must be Boolean")
    for key in ("repo", "repo_dir", "image", "problem_statement"):
        require(isinstance(task[key], str) and task[key].strip(), "Missing " + key)
        require("REPLACE" not in task[key], "Unfinished candidate field: " + key)
    source = task["source_paths"]
    require(isinstance(source, list) and source, "Predeclare an explicit source file allowlist")
    require(len(source) == len(set(source)), "Duplicate source paths")
    for p in source:
        relative_path(p)
        require(not any(x in ("test", "tests", "conftest.py", "pytest.ini", "tox.ini", "pyproject.toml", "setup.cfg", "setup.py")
                        for x in Path(p).parts), "Source allowlist cannot include tests/build/test configuration")
    treatment = task["treatment"]
    require(treatment["kind"] in ("synthetic", "historical"), "Declare treatment provenance")
    for key in ("mechanism", "evidence", "relevance", "reviewer"):
        require(isinstance(treatment.get(key), str) and treatment[key].strip(), "Missing treatment " + key)
        require("REPLACE" not in treatment[key], "Unfinished treatment " + key)
    if treatment["kind"] == "historical":
        sha(treatment["historical_commit"])
        require(bool(treatment.get("change_evidence")), "Historical cases need change provenance")
    files = treatment["files"]
    require(isinstance(files, list) and files, "Documentation bundle is empty")
    paths = [relative_path(x["path"]) for x in files]
    require(len(paths) == len(set(paths)), "Duplicate documentation path")
    require(not set(source) & set(paths), "Documentation and source allowlists overlap")
    require(not any(a.startswith(b + "/") or b.startswith(a + "/") for a in paths for b in paths if a != b),
            "Documentation bundle paths cannot contain each other")
    for item in files:
        if "symlink" in item:
            require(not os.path.isabs(item["symlink"]), "Documentation symlinks must be relative")
            normalized = os.path.normpath(str(Path(item["path"]).parent / item["symlink"]))
            require(normalized in paths, "A documentation symlink must resolve to another bundle entry")
            require("symlink" not in files[paths.index(normalized)], "Symlink chains are not supported")
        else:
            require(isinstance(item["current"], str) and isinstance(item["stale"], str), "Documents must be text")
            require("REPLACE" not in item["current"] + item["stale"], "Unfinished documentation")
    require(any(x.get("current") != x.get("stale") for x in files if "symlink" not in x), "No treatment difference")
    score = task["scoring"]
    for key in ("reference_patch", "acceptance_patch"):
        require(isinstance(score[key], str) and score[key].strip(), "Missing scoring " + key)
    for key in ("acceptance_tests", "regression_tests"):
        require(isinstance(score[key], list) and score[key], "Declare pytest node IDs for " + key)
        for node in score[key]:
            require(isinstance(node, str) and not node.startswith("-"), "Expected a test path/node ID")
            relative_path(node.split("::")[0])
    require(isinstance(score["timeout_seconds"], (int, float)) and score["timeout_seconds"] > 0,
            "Scoring timeout must be positive")
    return task


def manifest(path):
    from .util import load
    path = Path(path).resolve()
    data = load(path)
    require(data["schema_version"] == 1, "Unsupported manifest schema")
    tasks = data["tasks"]
    require(tasks and len({t["id"] for t in tasks}) == len(tasks), "Empty or duplicate tasks")
    for t in tasks:
        validate(t)
        t["repo_dir"] = str((path.parent / t["repo_dir"]).resolve())
        for name in ("acceptance_patch", "reference_patch"):
            t["scoring"][name] = str((path.parent / t["scoring"][name]).resolve())
    return tasks


def snapshot(task, destination):
    """Export only the declared commit. Never copy .git or later solution history."""
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    require(not any(destination.iterdir()), "Snapshot destination must be empty")
    repo = task["repo_dir"]
    actual = command(["git", "-C", repo, "rev-parse", task["base_commit"] + "^{commit}"])["stdout"].strip()
    require(actual == task["base_commit"], "Base SHA mismatch")
    archive = subprocess.check_output(["git", "-C", repo, "archive", "--format=tar", actual])
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for member in tar.getmembers():
            relative_path(member.name.rstrip("/"))
            require(member.isfile() or member.isdir() or member.issym(), "Unsupported archive entry")
            if member.issym():
                target = (destination / member.name).parent / member.linkname
                require(not os.path.isabs(member.linkname) and target.resolve().is_relative_to(destination.resolve()),
                        "Archive symlink escapes snapshot")
        # All member names and links checked before extraction; git archives contain no hard links.
        if hasattr(tarfile, "data_filter"):
            tar.extractall(destination, filter="data")
        else:  # Python 3.9 before extraction filters were backported.
            tar.extractall(destination)
    # Validate indirect symlink resolution as well.
    tree_hashes(destination)


def tree_hashes(root):
    root = Path(root).resolve()
    result = {}
    for p in sorted(root.rglob("*")):
        rel = str(p.relative_to(root))
        require(p.resolve().is_relative_to(root), "Symlink escapes repository: " + rel)
        if p.is_symlink():
            result[rel] = {"symlink": os.readlink(p)}
        elif p.is_file():
            result[rel] = {"sha256": digest(p.read_bytes()), "executable": bool(p.stat().st_mode & 0o111)}
    return result


def _safe_parent(root, rel):
    p = root / relative_path(rel)
    for parent in p.parents:
        if parent == root:
            break
        require(not parent.is_symlink(), "Parent directory is a symlink")
    return p


def treatment(root, task, condition):
    require(condition in CONDITIONS, "Invalid documentation condition")
    root = Path(root).resolve()
    for item in task["treatment"]["files"]:
        p = _safe_parent(root, item["path"])
        if p.is_symlink() or p.is_file():
            p.unlink()
        require(not p.exists(), "Bundle entry must be a file or symlink")
    if condition != "absent":
        for item in task["treatment"]["files"]:
            p = _safe_parent(root, item["path"])
            p.parent.mkdir(parents=True, exist_ok=True)
            if "symlink" in item:
                p.symlink_to(item["symlink"])
            else:
                p.write_text(item[condition])


def apply_patch(root, patch_path):
    text = Path(patch_path).read_bytes()
    require(text.strip(), "Scoring patch must not be empty")
    # git apply works outside a Git repository and rejects paths outside the work tree.
    command(["git", "apply", "--check", "--", str(patch_path)], cwd=root)
    command(["git", "apply", "--", str(patch_path)], cwd=root)


def transfer_source(candidate, destination, allowed):
    """Transfer only allowlisted regular source files, never candidate tests or config."""
    candidate, destination = Path(candidate).resolve(), Path(destination).resolve()
    for rel in allowed:
        src, dst = _safe_parent(candidate, rel), _safe_parent(destination, rel)
        require(not src.is_symlink(), "Candidate source is a symlink: " + rel)
        require(not src.exists() or src.is_file(), "Candidate source is not a regular file")
        if src.exists():
            require(not dst.is_symlink(), "Base source is a symlink")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        elif dst.exists():
            dst.unlink()
