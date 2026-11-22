"""Disposable Docker or Bubblewrap workspaces for task execution."""
import hashlib
import os
from pathlib import Path
import resource
import signal
import subprocess
import tempfile
import time
import uuid

from .util import command, require


def image_id(image):
    value = command(["docker", "image", "inspect", "--format", "{{.Id}}", image])["stdout"].strip()
    require(value.startswith("sha256:"), "Docker image is not available locally: " + image)
    return value


def environment_id(path):
    """Pin the bytes of a local task environment before collection."""
    root = Path(path).resolve()
    require(root.is_dir() and (root / "bin/python").exists(), "Local Python environment is unavailable: " + str(root))
    h = hashlib.sha256()
    for entry in sorted(root.rglob("*")):
        relative = str(entry.relative_to(root))
        if "__pycache__" in entry.parts or entry.suffix == ".pyc":
            continue
        h.update(relative.encode() + b"\0")
        if entry.is_symlink():
            h.update(b"link\0" + os.readlink(entry).encode() + b"\0")
        elif entry.is_file():
            h.update(b"file\0")
            with entry.open("rb") as source:
                for chunk in iter(lambda: source.read(1024 * 1024), b""):
                    h.update(chunk)
    return "sha256:" + h.hexdigest()


def sandbox_for(root, environment, limits, backend="docker"):
    if backend == "docker":
        return DockerSandbox(root, environment, limits)
    require(backend == "bubblewrap", "Unknown sandbox backend: " + str(backend))
    return BubblewrapSandbox(root, environment, limits)


class BubblewrapSandbox:
    """Run each command in a new user/PID/network namespace with one persistent workspace."""
    def __init__(self, root, environment, limits):
        self.root = Path(root).resolve()
        self.environment = Path(environment).resolve()
        self.limits = limits
        self.alive = False
        self.tmp = None

    def __enter__(self):
        require(Path("/usr/bin/bwrap").exists(), "Bubblewrap is unavailable")
        require(self.environment.is_dir(), "Local task environment is unavailable")
        self.tmp = tempfile.TemporaryDirectory(prefix="stale-bwrap-")
        self.alive = True
        return self

    def stop(self):
        self.alive = False
        if self.tmp:
            self.tmp.cleanup()
            self.tmp = None

    def __exit__(self, *_):
        self.stop()

    def run(self, shell, timeout):
        require(self.alive, "Sandbox has stopped")
        start = time.monotonic()
        cap = self.limits.get("max_log_bytes", 2_000_000)
        parents = list(reversed(self.environment.parents))
        directories = [str(p) for p in parents if str(p) != "/"]
        argv = ["/usr/bin/bwrap", "--unshare-user", "--unshare-pid", "--unshare-net",
                "--unshare-ipc", "--unshare-uts", "--die-with-parent", "--new-session",
                "--clearenv", "--ro-bind", "/usr", "/usr", "--ro-bind", "/etc/alternatives", "/etc/alternatives",
                "--ro-bind", "/lib", "/lib",
                "--ro-bind", "/lib64", "/lib64", "--ro-bind", "/bin", "/bin",
                "--proc", "/proc", "--dev", "/dev"]
        for directory in directories:
            argv += ["--dir", directory]
        argv += ["--ro-bind", str(self.environment), str(self.environment),
                 "--bind", str(self.root), "/workspace", "--bind", self.tmp.name, "/tmp",
                 "--chdir", "/workspace", "--setenv", "HOME", "/tmp",
                 "--setenv", "PATH", str(self.environment / "bin") + ":/usr/local/bin:/usr/bin:/bin",
                 "--setenv", "PYTHONPATH", "/workspace:/workspace/src",
                 "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
                 "--setenv", "PYTHONNOUSERSITE", "1", "--setenv", "PIP_NO_INDEX", "1",
                 "/bin/sh", "-c", shell]
        def restrict():
            size = self.limits.get("memory", "4g")
            scale = 1024 ** (3 if size[-1].lower() == "g" else 2)
            memory_bytes = int(size[:-1]) * scale
            resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))
            if hasattr(os, "sched_getaffinity"):
                cores = sorted(os.sched_getaffinity(0))[:int(self.limits.get("cpus", 2))]
                os.sched_setaffinity(0, cores)
        timed_out = output_limit = False
        with tempfile.TemporaryFile() as output:
            p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=output,
                                 stderr=subprocess.STDOUT, start_new_session=True, preexec_fn=restrict)
            while p.poll() is None:
                if time.monotonic() - start > timeout:
                    timed_out = True
                if os.fstat(output.fileno()).st_size >= cap:
                    output_limit = True
                if timed_out or output_limit:
                    try:
                        os.killpg(p.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    break
                time.sleep(0.02)
            p.wait()
            output.seek(0)
            data = output.read(cap)
        if timed_out or output_limit or p.returncode < 0:
            self.stop()
        return {"command": shell, "returncode": p.returncode, "timed_out": timed_out,
                "output": data.decode("utf-8", "replace"),
                "output_limit_reached": output_limit or len(data) >= cap,
                "seconds": time.monotonic() - start}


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
