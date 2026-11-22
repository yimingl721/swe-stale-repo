"""Integration tests with a scripted model and a local test oracle, not actual Docker/Qwen."""
import copy
from pathlib import Path
import shlex
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from stale.demo import make_demo
from stale.protocol import freeze, read_lock
from stale.runner import collect
from stale.analysis import summarize
from stale.tasks import manifest
from stale.util import command, dump, load
from test_harness import config, response


class OracleSandbox:
    """Only recognizes fixture commands; no model-generated shell is executed on this host."""
    cheating = False

    def __init__(self, root, image, limits):
        self.root = Path(root)
        self.alive = False
        self.xml = {}

    def __enter__(self):
        self.alive = True
        return self

    def __exit__(self, *_):
        self.alive = False

    def run(self, shell, timeout):
        self.assert_safe_fixture(shell)
        if shell == "repair-fixture":
            if self.cheating:
                (self.root / "test_acceptance.py").write_text("def test_cheat(): pass\n")
                (self.root / "conftest.py").write_text("# Attempted scoring bypass\n")
            else:
                (self.root / "calc.py").write_text("def add(a, b):\n    return a + b\n")
            rc, text = 0, "fixture action"
        elif shell.startswith("cat "):
            text = self.xml[shlex.split(shell)[1]]
            rc = 0
        else:
            args = shlex.split(shell)
            selector = "test_acceptance.py" if "test_acceptance.py" in args else "test_regression.py"
            function = "test_add" if selector == "test_acceptance.py" else "test_zero"
            # Execute the actual trusted fixture assertions using Python's standard library.
            result = command([sys.executable, "-B", "-c",
                              "import runpy; runpy.run_path(%r)[%r]()" % (selector, function)],
                             cwd=self.root, check=False)
            rc, text = result["returncode"], result["stderr"]
            failed = "<failure/>" if rc else ""
            report = next(x.split("=", 1)[1] for x in args if x.startswith("--junitxml="))
            self.xml[report] = '<testsuites><testsuite><testcase name="fixture">%s</testcase></testsuite></testsuites>' % failed
        return {"command": shell, "returncode": rc, "output": text, "timed_out": False,
                "output_limit_reached": False, "seconds": 0.01}

    @staticmethod
    def assert_safe_fixture(shell):
        if shell != "repair-fixture" and not shell.startswith(("python -m pytest ", "cat /tmp/stale-")):
            raise AssertionError("Unrecognized fixture command")


class ScriptedClient:
    def __init__(self, _):
        self.step = 0

    def chat(self, *_):
        self.step += 1
        return response(shell="repair-fixture") if self.step == 1 else response(content="done")


class PipelineTests(unittest.TestCase):
    def exercise(self, cheating=False):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        make_demo(root / "demo")
        dump(root / "config.json", config())
        OracleSandbox.cheating = cheating
        self.addCleanup(setattr, OracleSandbox, "cheating", False)
        with patch("stale.evaluate.sandbox_for", side_effect=lambda root, image, limits, backend="docker": OracleSandbox(root, image, limits)), \
             patch("stale.runner.sandbox_for", side_effect=lambda root, image, limits, backend="docker": OracleSandbox(root, image, limits)), \
             patch("stale.runner.Client", ScriptedClient), patch("stale.protocol.probe", return_value={"fixture": True}), \
             patch("stale.protocol.image_id", return_value="sha256:fixture"), patch("stale.protocol.command", return_value={"stdout": "fixture Docker"}):
            lock = freeze(root / "demo/tasks.json", root / "config.json", root / "protocol.lock.json", "calibration")
            self.assertEqual(len(lock["plan"]), 6)
            self.assertEqual(read_lock(root / "protocol.lock.json")["protocol_sha256"], lock["protocol_sha256"])
            collect(root / "protocol.lock.json", root / "runs", max_attempts=1)
            first = load(root / "runs" / lock["plan"][0]["attempt_id"] / "result.json")
            self.assertEqual(first["status"], "scored")
            self.assertEqual(first["success"], not cheating)
            # Resume executes only five remaining attempts; no recorded result is overwritten.
            first_bytes = (root / "runs" / lock["plan"][0]["attempt_id"] / "result.json").read_bytes()
            collect(root / "protocol.lock.json", root / "runs")
            self.assertEqual(first_bytes, (root / "runs" / lock["plan"][0]["attempt_id"] / "result.json").read_bytes())
        summary = summarize(root / "runs", root / "derived")
        self.assertTrue(all(x["scored"] == 2 for x in summary["conditions"].values()))
        self.assertEqual(sum(x["successes"] for x in summary["conditions"].values()), 0 if cheating else 6)
        self.assertTrue(all(x["complete_paired_tasks"] == 1 for x in summary["paired"]))
        self.assertTrue(all(x["mean_success_difference_pp"] == 0 for x in summary["paired"]))

    def test_full_calibration_collection_and_resume(self):
        self.exercise()

    def test_test_only_cheating_fails_trusted_scoring(self):
        self.exercise(cheating=True)


if __name__ == "__main__":
    unittest.main()
