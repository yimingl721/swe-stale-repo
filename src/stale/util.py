"""Small, dependency-free helpers shared by the harness."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import subprocess
import time


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(value).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def load(path):
    return json.loads(Path(path).read_text())


def relative_path(value):
    if not isinstance(value, str):
        raise ValueError("Repository paths must be strings")
    p = PurePosixPath(value)
    if (not isinstance(value, str) or not value or p.is_absolute()
            or ".." in p.parts or ".git" in p.parts or str(p) != value):
        raise ValueError("Expected a normalized repository-relative path: %r" % value)
    return value


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,150}", value):
        raise ValueError("Invalid identifier: %r" % value)
    return value


def sha(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value):
        raise ValueError("Use an exact 40-character commit SHA, not a moving ref")
    return value


def require(condition, message):
    if not condition:
        raise ValueError(message)


def command(argv, cwd=None, timeout=60, input_bytes=None, check=True):
    """Run trusted harness argv, killing the whole process group on timeout."""
    start = time.monotonic()
    p = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.PIPE if input_bytes is not None else subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    timed_out = False
    try:
        out, err = p.communicate(input=input_bytes, timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(p.pid, signal.SIGKILL)
        out, err = p.communicate()
    result = {"argv": argv, "returncode": p.returncode, "stdout": out.decode("utf-8", "replace"),
              "stderr": err.decode("utf-8", "replace"), "timed_out": timed_out,
              "seconds": time.monotonic() - start}
    if check and (timed_out or p.returncode):
        raise RuntimeError("Command failed: %s\n%s" % (argv, result["stderr"][-4000:]))
    return result


def code_fingerprint():
    return {p.name: digest(p.read_bytes()) for p in sorted(Path(__file__).parent.glob("*.py"))}
