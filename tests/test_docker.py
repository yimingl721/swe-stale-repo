"""Optional real-container integration; still synthetic and never a model research run."""
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from stale.demo import make_demo
from stale.evaluate import evaluate, validate_controls
from stale.sandbox import DockerSandbox, image_id
from stale.tasks import apply_patch, manifest, snapshot
from test_harness import config


@unittest.skipUnless(os.environ.get("STALE_DOCKER_INTEGRATION") == "1" and shutil.which("docker"),
                     "Opt-in Docker integration requires Docker and stale-demo:local image")
class DockerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        make_demo(self.root / "demo")
        self.task = manifest(self.root / "demo/tasks.json")[0]
        self.image = image_id("stale-demo:local")
        self.limits = config()["limits"]

    def test_baseline_reference_and_test_cheating(self):
        base = evaluate(self.task, self.limits, self.image)
        reference = evaluate(self.task, self.limits, self.image, reference=True)
        validate_controls(base, reference)
        candidate = self.root / "candidate"
        snapshot(self.task, candidate)
        (candidate / "test_acceptance.py").write_text("def test_cheat(): pass\n")
        (candidate / "conftest.py").write_text("raise RuntimeError('candidate test config must never be scored')\n")
        cheated = evaluate(self.task, self.limits, self.image, candidate=candidate)
        self.assertFalse(cheated["passed"])
        self.assertEqual(cheated["acceptance"]["counts"]["failures"], 1)
        apply_patch(candidate, self.task["scoring"]["reference_patch"])
        repaired = evaluate(self.task, self.limits, self.image, candidate=candidate)
        self.assertTrue(repaired["passed"])

    def test_container_cannot_reach_network_and_timeout_stops_it(self):
        work = self.root / "workspace"
        work.mkdir()
        with DockerSandbox(work, self.image, self.limits) as box:
            check = box.run("python -c 'import socket; s=socket.socket(); s.settimeout(1); assert s.connect_ex((\"1.1.1.1\", 80)) != 0'", 5)
            self.assertEqual(check["returncode"], 0)
            check = box.run("test ! -e /var/run/docker.sock", 5)
            self.assertEqual(check["returncode"], 0)
            check = box.run("sleep 30", 0.2)
            self.assertTrue(check["timed_out"])
            self.assertFalse(box.alive)


if __name__ == "__main__":
    unittest.main()
