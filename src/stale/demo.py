"""A clearly synthetic calibration fixture, NEVER a benchmark research result."""
from pathlib import Path

from .util import command, dump, require


def make_demo(output):
    output = Path(output).resolve()
    require(not output.exists(), "Demo destination exists")
    repo = output / "repo"
    repo.mkdir(parents=True)
    (repo / "calc.py").write_text("def add(a, b):\n    return a - b\n")
    (repo / "test_regression.py").write_text("from calc import add\n\ndef test_zero():\n    assert add(0, 0) == 0\n")
    current = "Contributor guide\nRun tests with python -m pytest.\n"
    (repo / "CONTRIBUTING.md").write_text(current)
    command(["git", "init", str(repo)])
    command(["git", "-C", str(repo), "add", "."])
    command(["git", "-C", str(repo), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
             "-c", "commit.gpgsign=false", "commit", "-m", "Synthetic calibration base"])
    base = command(["git", "-C", str(repo), "rev-parse", "HEAD"])["stdout"].strip()
    (output / "reference.patch").write_text("--- a/calc.py\n+++ b/calc.py\n@@ -1,2 +1,2 @@\n def add(a, b):\n-    return a - b\n+    return a + b\n")
    (output / "acceptance.patch").write_text("--- /dev/null\n+++ b/test_acceptance.py\n@@ -0,0 +1,4 @@\n+from calc import add\n+\n+def test_add():\n+    assert add(2, 3) == 5\n")
    task = {"id": "synthetic-add", "repo": "synthetic/calibration", "base_commit": base,
            "repo_dir": "repo", "image": "stale-demo:local", "phase": "calibration", "approved": True,
            "problem_statement": "The add function returns incorrect results for positive integers. Fix it without changing tests.",
            "source_paths": ["calc.py"], "treatment": {
                "kind": "synthetic", "mechanism": "obsolete_command",
                "evidence": "No setup.py exists in the pinned fixture; python -m pytest is validated by freeze controls.",
                "relevance": "The contributor guide describes how to run this task's tests.", "reviewer": "synthetic fixture",
                "files": [{"path": "CONTRIBUTING.md", "current": current,
                           "stale": current.replace("python -m pytest", "python setup.py test")}]},
            "scoring": {"reference_patch": "reference.patch", "acceptance_patch": "acceptance.patch",
                        "acceptance_tests": ["test_acceptance.py"], "regression_tests": ["test_regression.py"],
                        "python": "python", "timeout_seconds": 30}}
    dump(output / "tasks.json", {"schema_version": 1, "tasks": [task]})
    return {"manifest": str(output / "tasks.json"), "phase": "calibration", "research_data": False}
