"""Disposable Docker workspaces; the agent never receives Docker or host access."""
import os
from pathlib import Path
import subprocess
import tempfile
import time
import uuid

from .util import command, require


def image_id(image):
    value = command(["docker", "image", "inspect", "--format", "{{.Id}}", image])["stdout"].strip()
    require(value.startswith("sha256:"), "Docker image is not available locally: " + image)
    return value


class DockerSandbox:
    def __init__(self, root, image, limits):
        self.root = Path(root).resolve()
        self.image, self.limits = image, limits
        self.name = "stale-" + uuid.uuid4().hex
        self.alive = False

    def __enter__(self):
        command(["docker", "run", "--detach", "--name", self.name,
                 "--network", "none", "--read-only", "--cap-drop", "ALL",
                 "--security-opt", "no-new-privileges", "--pids-limit", "256",
                 "--memory", self.limits["memory"], "--cpus", str(self.limits["cpus"]),
                 "--user", "%s:%s" % (os.getuid(), os.getgid()),
                 "--tmpfs", "/tmp:rw,nosuid,size=512m,mode=1777",
                 "--env", "HOME=/tmp", "--env", "PYTHONDONTWRITEBYTECODE=1",
                 "--env", "PIP_NO_INDEX=1", "--env", "PYTHONNOUSERSITE=1",
                 "--mount", "type=bind,src=%s,dst=/workspace" % self.root,
                 "--workdir", "/workspace", "--entrypoint", "/bin/sh",
                 self.image, "-c", "while :; do sleep 3600; done"], timeout=60)
        self.alive = True
        return self

    def stop(self):
        if self.alive:
            command(["docker", "rm", "--force", self.name], timeout=30, check=False)
            self.alive = False

    def __exit__(self, *_):
        self.stop()

    def run(self, shell, timeout):
        require(self.alive, "Container has stopped")
        start = time.monotonic()
        # Spool output to disk rather than keeping unbounded shell output in memory.
        # The CLI file-size limit bounds the spool; a killed CLI also stops the container below.
        import resource
        cap = self.limits.get("max_log_bytes", 2_000_000)

        def restrict_output():
            resource.setrlimit(resource.RLIMIT_FSIZE, (cap, cap))

        with tempfile.TemporaryFile() as output:
            p = subprocess.Popen(["docker", "exec", self.name, "/bin/sh", "-c", shell],
                                 stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
                                 start_new_session=True, preexec_fn=restrict_output)
            timed_out = False
            try:
                p.wait(timeout=max(0.001, timeout))
            except subprocess.TimeoutExpired:
                import signal
                timed_out = True
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            if timed_out or p.returncode < 0:
                # Killing docker exec alone does not kill processes inside its container.
                self.stop()
            output.seek(0)
            data = output.read(cap)
        return {"command": shell, "returncode": p.returncode, "timed_out": timed_out,
                "output": data.decode("utf-8", "replace"), "output_limit_reached": len(data) >= cap,
                "seconds": time.monotonic() - start}
