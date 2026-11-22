"""CPU-only tests; fake model/sandbox results are NEVER study observations."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from stale.agent import run_agent
from stale.analysis import summarize
from stale.demo import make_demo
from stale.evaluate import parse_junit, scored_success, validate_controls
from stale.model import Client, ModelError, Usage, parse_message
from stale.protocol import read_lock, schedule, validate_config
from stale.tasks import apply_patch, manifest, snapshot, transfer_source, tree_hashes, treatment, validate
from stale.util import canonical, code_fingerprint, command, digest, dump, relative_path


ROOT = Path(__file__).resolve().parents[1]


def config():
    value = json.loads((ROOT / "configs/qwen3-coder.example.json").read_text())
    value["model"].update(revision="a" * 40, vllm_version="test-version", deployment_record="CPU test fixture only")
    return value


def response(shell=None, content=None, finish="stop", usage=True):
    msg = {"role": "assistant", "content": content}
    if shell is not None:
        msg["tool_calls"] = [{"id": "call1", "type": "function", "function": {
            "name": "shell", "arguments": json.dumps({"command": shell})}}]
    value = {"choices": [{"message": msg, "finish_reason": finish}]}
    if usage:
        value["usage"] = {"prompt_tokens": 100, "completion_tokens": 10,
                          "prompt_tokens_details": {"cached_tokens": 50}}
    return value


def score(passed=True):
    return {"passed": passed, "returncode": 0 if passed else 1,
            "counts": {"tests": 2, "failures": 0 if passed else 1, "errors": 0, "skipped": 0}}


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        make_demo(self.root / "demo")
        self.task = manifest(self.root / "demo/tasks.json")[0]

    def test_snapshot_excludes_history_and_later_repairs(self):
        repo = Path(self.task["repo_dir"])
        (repo / "calc.py").write_text("# later solution\n")
        command(["git", "-C", str(repo), "add", "."])
        command(["git", "-C", str(repo), "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-m", "Later repair"])
        target = self.root / "snapshot"
        snapshot(self.task, target)
        self.assertFalse((target / ".git").exists())
        self.assertIn("a - b", (target / "calc.py").read_text())

    def test_three_variants_change_only_selected_bundle(self):
        target = self.root / "snapshot"
        snapshot(self.task, target)
        baseline = tree_hashes(target)
        for condition in ("current", "stale", "absent"):
            treatment(target, self.task, condition)
            after = tree_hashes(target)
            for name in baseline:
                if name != "CONTRIBUTING.md":
                    self.assertEqual(baseline[name], after[name])
        self.assertFalse((target / "CONTRIBUTING.md").exists())

    def test_symlink_bundle_removes_both_paths(self):
        self.task["treatment"]["files"].append({"path": "docs/contributing.md", "symlink": "../CONTRIBUTING.md"})
        validate(self.task)
        target = self.root / "snapshot"
        snapshot(self.task, target)
        treatment(target, self.task, "stale")
        self.assertIn("setup.py", (target / "docs/contributing.md").read_text())
        treatment(target, self.task, "absent")
        self.assertFalse((target / "docs/contributing.md").is_symlink())

    def test_source_transfer_rejects_test_cheating(self):
        candidate, trusted = self.root / "candidate", self.root / "trusted"
        snapshot(self.task, candidate)
        snapshot(self.task, trusted)
        apply_patch(trusted, self.task["scoring"]["acceptance_patch"])
        (candidate / "test_acceptance.py").write_text("def test_cheat(): pass\n")
        (candidate / "conftest.py").write_text("raise Exception('cheat')\n")
        transfer_source(candidate, trusted, self.task["source_paths"])
        self.assertIn("assert add(2, 3) == 5", (trusted / "test_acceptance.py").read_text())
        self.assertFalse((trusted / "conftest.py").exists())
        # Execute the trusted acceptance behavior without needing pytest installed on this host.
        check = command([sys.executable, "-B", "-c", "from calc import add; assert add(2, 3) == 5"], cwd=trusted, check=False)
        self.assertNotEqual(check["returncode"], 0)
        apply_patch(candidate, self.task["scoring"]["reference_patch"])
        transfer_source(candidate, trusted, self.task["source_paths"])
        check = command([sys.executable, "-B", "-c", "from calc import add; assert add(2, 3) == 5"], cwd=trusted)
        self.assertEqual(check["returncode"], 0)

    def test_source_symlink_is_rejected(self):
        candidate, target = self.root / "candidate", self.root / "target"
        snapshot(self.task, candidate)
        snapshot(self.task, target)
        (candidate / "calc.py").unlink()
        (candidate / "calc.py").symlink_to("CONTRIBUTING.md")
        with self.assertRaises(ValueError):
            transfer_source(candidate, target, ["calc.py"])

    def test_source_deletion_is_transferred(self):
        candidate, target = self.root / "candidate", self.root / "target"
        snapshot(self.task, candidate)
        snapshot(self.task, target)
        (candidate / "calc.py").unlink()
        transfer_source(candidate, target, ["calc.py"])
        self.assertFalse((target / "calc.py").exists())

    def test_validation_rejects_unreviewed_fields_and_test_allowlists(self):
        for key, value in (("base_commit", "main"), ("source_paths", ["tests/test_x.py"]),
                           ("image", "REPLACE"), ("source_paths", ["../calc.py"])):
            bad = copy.deepcopy(self.task)
            bad[key] = value
            with self.assertRaises(ValueError):
                validate(bad)

    def test_external_symlink_archive_rejected(self):
        repo = Path(self.task["repo_dir"])
        (repo / "outside").symlink_to("../../outside")
        command(["git", "-C", str(repo), "add", "outside"])
        command(["git", "-C", str(repo), "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-m", "Unsafe fixture"])
        self.task["base_commit"] = command(["git", "-C", str(repo), "rev-parse", "HEAD"])["stdout"].strip()
        with self.assertRaises(ValueError):
            snapshot(self.task, self.root / "target")


class ModelTests(unittest.TestCase):
    def test_usage_does_not_double_count_cached_tokens(self):
        usage = Usage()
        usage.add(response())
        usage.add(response())
        self.assertEqual(usage.summary()["prompt_tokens"], 200)
        self.assertEqual(usage.summary()["cached_prompt_tokens"], 100)

    def test_missing_usage_is_not_zero(self):
        usage = Usage()
        usage.add(response(usage=False))
        self.assertIsNone(usage.summary()["prompt_tokens"])

    def test_unparsed_xml_is_not_final_answer(self):
        with self.assertRaises(ValueError):
            parse_message(response(content="<tool_call><function=shell>"))

    def test_qwen25_bare_json_shell_adapter_is_opt_in(self):
        raw = response(content='{"name":"shell","arguments":{"command":"pwd"}}')
        self.assertNotIn("tool_calls", parse_message(raw)[0])
        adapted, _ = parse_message(raw, bare_json_tools=True)
        self.assertIsNone(adapted["content"])
        self.assertEqual(json.loads(adapted["tool_calls"][0]["function"]["arguments"]), {"command": "pwd"})
        with self.assertRaises(ValueError):
            parse_message(response(content='{"name":"shell","arguments":{"other":"pwd"}}'),
                          bare_json_tools=True)

    def test_client_sends_declared_sampler_and_budget(self):
        client = Client(config()["model"])
        with patch.object(client, "request", return_value=response()) as mocked:
            client.chat([], 42, 123, 5)
        payload = mocked.call_args.args[1]
        self.assertEqual(payload["max_tokens"], 123)
        self.assertEqual(payload["seed"], 42)
        self.assertEqual(payload["top_k"], 20)
        self.assertFalse(payload["parallel_tool_calls"])

    def test_agent_executes_tools_and_uses_fresh_context(self):
        class FakeSandbox:
            alive = True
            def run(self, shell, timeout):
                return {"command": shell, "returncode": 1, "output": "diagnostic failure", "timed_out": False}
        class FakeClient:
            def __init__(self):
                self.calls = []
            def chat(self, messages, seed, limit, timeout):
                self.calls.append(copy.deepcopy(messages))
                return response(shell="cat CONTRIBUTING.md") if len(self.calls) == 1 else response(content="done")
        client = FakeClient()
        events = []
        result = run_agent(client, FakeSandbox(), "repair", config(), 4, lambda k, v: events.append((k, v)))
        self.assertEqual(result["termination"], "completed")
        self.assertEqual(result["nonzero_shell_calls"], 1)
        self.assertEqual(result["prompt_tokens"], 200)
        self.assertEqual(len(client.calls[0]), 2)
        self.assertEqual(client.calls[1][-1]["role"], "tool")
        self.assertNotIn("stale", client.calls[0][1]["content"])

    def test_invalid_tool_call_stops_before_service_history_is_poisoned(self):
        class FakeSandbox:
            alive = True
            def run(self, shell, timeout):
                raise AssertionError("Invalid shell call must not execute")
        client = unittest.mock.Mock()
        bad = response(shell="pwd")
        bad["choices"][0]["message"]["tool_calls"][0]["function"]["name"] = "invalid final prose"
        client.chat.return_value = bad
        events = []
        result = run_agent(client, FakeSandbox(), "repair", config(), 0,
                           lambda kind, value: events.append((kind, value)))
        self.assertEqual(result["termination"], "protocol_error")
        self.assertEqual(result["tool_protocol_errors"], 1)
        self.assertEqual(client.chat.call_count, 1)
        self.assertTrue(any(kind == "tool_protocol_error" for kind, _ in events))

    def test_output_budget_is_enforced_before_another_request(self):
        c = config()
        c["limits"]["max_total_completion_tokens"] = 10
        class FakeSandbox:
            alive = True
            def run(self, shell, timeout):
                return {"returncode": 0, "output": "ok", "timed_out": False}
        client = unittest.mock.Mock()
        client.chat.return_value = response(shell="ls")
        result = run_agent(client, FakeSandbox(), "repair", c, 0, lambda *_: None)
        self.assertEqual(result["termination"], "token_limit")
        self.assertEqual(client.chat.call_count, 1)
        self.assertEqual(client.chat.call_args.args[2], 10)

    def test_service_error_and_context_limit_are_distinct(self):
        for context, expected in ((True, "context_limit"), (False, "service_error")):
            client = unittest.mock.Mock()
            client.chat.side_effect = ModelError("error", 400, context)
            result = run_agent(client, object(), "repair", config(), 0, lambda *_: None)
            self.assertEqual(result["termination"], expected)


class ProtocolTests(unittest.TestCase):
    def test_schedule_is_balanced_reproducible_and_paired(self):
        tasks = [{"id": "a"}, {"id": "b"}]
        plan = schedule(tasks, 2, 9)
        self.assertEqual(plan, schedule(tasks, 2, 9))
        self.assertEqual(len(plan), 12)
        for task in tasks:
            for r in (1, 2):
                matched = [x for x in plan if x["task_id"] == task["id"] and x["repetition"] == r]
                self.assertEqual({x["condition"] for x in matched}, {"current", "stale", "absent"})
                self.assertEqual(len({x["seed"] for x in matched}), 1)

    def test_config_requires_pinned_model_and_actual_deployment(self):
        validate_config(config())
        value = config()
        value["model"]["revision"] = "main"
        with self.assertRaises(ValueError):
            validate_config(value)
        value = config()
        value["model"]["model"] = "Qwen/Qwen2.5-Coder-32B-Instruct"
        value["model"]["tool_call_format"] = "bare_json_fallback"
        validate_config(value)
        value["model"]["model"] = "unreviewed/model"
        with self.assertRaises(ValueError):
            validate_config(value)
        value["model"]["model"] = "Qwen/Qwen3-Coder-30B-A3B-Instruct"
        with self.assertRaises(ValueError):
            validate_config(value)
        value["model"]["model"] = "mistralai/Devstral-Small-2507"
        value["model"].pop("tool_call_format")
        validate_config(value)

    def test_controls_reject_collection_errors(self):
        baseline = {"acceptance": score(False), "regression": score()}
        reference = {"acceptance": score(), "regression": score(), "passed": True}
        validate_controls(baseline, reference)
        baseline["acceptance"]["counts"]["errors"] = 1
        with self.assertRaises(ValueError):
            validate_controls(baseline, reference)

    def test_junit_counts_and_time_limit_outcomes(self):
        result = parse_junit('<testsuites><testsuite><testcase/><testcase><failure/></testcase><testcase><skipped/></testcase></testsuite></testsuites>')
        self.assertEqual(result, {"tests": 3, "failures": 1, "errors": 0, "skipped": 1})
        scores = {"passed": True, "acceptance": score(), "regression": score()}
        controls = {"reference": scores}
        self.assertTrue(scored_success(scores, controls, "completed"))
        self.assertFalse(scored_success(scores, controls, "wall_timeout"))
        changed = copy.deepcopy(scores)
        changed["acceptance"]["counts"]["tests"] = 1
        self.assertFalse(scored_success(changed, controls, "completed"))

    def test_lock_tampering_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            value = {"config": config(), "harness": code_fingerprint(), "tasks": []}
            value["protocol_sha256"] = digest(canonical(value).encode())
            path = Path(tmp) / "lock.json"
            dump(path, value)
            read_lock(path)
            value["config"]["seed"] += 1
            dump(path, value)
            with self.assertRaises(ValueError):
                read_lock(path)

    def test_missing_attempts_never_become_failures_or_complete_pairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = schedule([{"id": "a"}], 2, 1)
            dump(root / "protocol.json", {"plan": plan, "config": config(), "phase": "calibration", "protocol_sha256": "test"})
            row = plan[0]
            attempt = root / row["attempt_id"]
            attempt.mkdir()
            (attempt / "trace.jsonl").write_text("{}\n")
            dump(attempt / "result.json", {**row, "status": "scored", "success": True, "protocol_sha256": "test",
                                          "trace_sha256": digest((attempt / "trace.jsonl").read_bytes())})
            summary = summarize(root, root / "analysis")
            self.assertEqual(sum(x["not_run"] for x in summary["conditions"].values()), 5)
            self.assertTrue(all(x["complete_paired_tasks"] == 0 for x in summary["paired"]))


if __name__ == "__main__":
    unittest.main()
