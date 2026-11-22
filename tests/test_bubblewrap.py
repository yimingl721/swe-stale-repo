"""Opt-in checks for the local, Docker-free sandbox."""
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from stale.sandbox import BubblewrapSandbox, environment_id


@unittest.skipUnless(os.environ.get("STALE_BWRAP_ENV") and shutil.which("bwrap"),
                     "Set STALE_BWRAP_ENV to a local Python environment")
class BubblewrapTests(unittest.TestCase):
    def test_workspace_tmp_and_host_isolation(self):
        with tempfile.TemporaryDirectory() as outer:
            root = Path(outer) / "workspace"
            root.mkdir()
            secret = Path(outer) / "private.txt"
            secret.write_text("unavailable to task")
            limits = {"memory": "4g", "cpus": 2, "max_log_bytes": 100000}
            env = os.environ["STALE_BWRAP_ENV"]
            self.assertTrue(environment_id(env).startswith("sha256:"))
            with BubblewrapSandbox(root, env, limits) as sandbox:
                first = sandbox.run("printf hello > /tmp/message; printf fixed > result.txt", 5)
                self.assertEqual(first["returncode"], 0)
                second = sandbox.run("cat /tmp/message; test ! -e " + str(secret), 5)
                self.assertEqual(second["output"], "hello")
                self.assertEqual(second["returncode"], 0)
                network = sandbox.run("python -c 'import socket; socket.create_connection((\"1.1.1.1\", 80), 1)'", 5)
                self.assertNotEqual(network["returncode"], 0)
            self.assertEqual((root / "result.txt").read_text(), "fixed")

    def test_timeout_stops_sandbox(self):
        with tempfile.TemporaryDirectory() as root:
            limits = {"memory": "4g", "cpus": 2, "max_log_bytes": 100000}
            with BubblewrapSandbox(root, os.environ["STALE_BWRAP_ENV"], limits) as sandbox:
                result = sandbox.run("sleep 10", 0.2)
                self.assertTrue(result["timed_out"])
                self.assertFalse(sandbox.alive)


if __name__ == "__main__":
    unittest.main()
