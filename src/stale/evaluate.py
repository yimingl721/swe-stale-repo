"""Trusted pytest evaluation in a fresh isolated workspace with original tests."""
from pathlib import Path
import shlex
import tempfile
import uuid
import xml.etree.ElementTree as ET

from .sandbox import sandbox_for
from .tasks import apply_patch, snapshot, transfer_source, treatment
from .util import require


def parse_junit(text):
    root = ET.fromstring(text)
    cases = root.findall(".//testcase") if root.tag != "testcase" else [root]
    return {"tests": len(cases), "failures": sum(c.find("failure") is not None for c in cases),
            "errors": sum(c.find("error") is not None for c in cases),
            "skipped": sum(c.find("skipped") is not None for c in cases)}


def pytest_suite(sandbox, task, suite):
    score = task["scoring"]
    report = "/tmp/stale-" + uuid.uuid4().hex + ".xml"
    argv = [score.get("python", "python"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
            *score[suite + "_tests"], "--junitxml=" + report]
    result = sandbox.run(shlex.join(argv), score["timeout_seconds"])
    result["counts"] = None
    if sandbox.alive and not result["timed_out"]:
        xml = sandbox.run("cat " + shlex.quote(report), 10)
        if xml["returncode"] == 0 and not xml["output_limit_reached"]:
            try:
                result["counts"] = parse_junit(xml["output"])
            except ET.ParseError:
                pass
    c = result["counts"]
    result["passed"] = bool(result["returncode"] == 0 and c and c["tests"] > c["skipped"]
                            and c["errors"] == c["failures"] == 0)
    return result


def evaluate(task, limits, image, candidate=None, reference=False, condition="current", backend="docker"):
    result = {}
    # Fresh workspace and a separate sandbox for each suite. No candidate-installed tools,
    # cached bytecode, changed tests, or background processes survive into trusted scoring.
    for suite in ("acceptance", "regression"):
        with tempfile.TemporaryDirectory(prefix="stale-eval-") as temporary:
            root = Path(temporary)
            snapshot(task, root)
            treatment(root, task, condition)
            if reference:
                apply_patch(root, task["scoring"]["reference_patch"])
            if candidate is not None:
                transfer_source(candidate, root, task["source_paths"])
            apply_patch(root, task["scoring"]["acceptance_patch"])
            with sandbox_for(root, image, limits, backend) as sandbox:
                result[suite] = pytest_suite(sandbox, task, suite)
    result["passed"] = all(result[x]["passed"] for x in ("acceptance", "regression"))
    return result


def validate_controls(base, reference):
    for label, scores in (("baseline", base), ("reference", reference)):
        for suite in ("acceptance", "regression"):
            c = scores[suite]["counts"]
            require(c and c["tests"] > c["skipped"] and c["errors"] == 0,
                    "%s %s has collection/environment errors or no active tests" % (label, suite))
    require(base["regression"]["passed"], "Baseline regression tests must pass")
    require(base["acceptance"]["returncode"] == 1 and base["acceptance"]["counts"]["failures"] > 0,
            "Baseline acceptance must fail assertions, not collection/setup")
    require(reference["passed"], "Reference fix must pass both suites")
    for suite in ("acceptance", "regression"):
        require(base[suite]["counts"]["tests"] == reference[suite]["counts"]["tests"],
                "Baseline/reference test discovery count differs")


def scored_success(scores, controls, termination):
    return bool(termination == "completed" and scores["passed"] and all(
        scores[suite]["counts"]["tests"] == controls["reference"][suite]["counts"]["tests"]
        for suite in ("acceptance", "regression")))
