# Controller guide (swe-stale-repo)

Controlled experiments on **current vs. stale vs. absent task-relevant repository documentation**.
First model: **`Qwen/Qwen3-Coder-30B-A3B-Instruct`**, self-hosted through vLLM.

**Status:** executable controller with Docker and Docker-free Bubblewrap backends, CPU tests,
and a synthetic calibration fixture. See `HANDOFF.md` for actual Gandalf run status.
See [GitHub Actions](https://github.com/yimingl721/swe-stale-repo/actions) for actual CI execution status.
The existing R2 Codex pilot remains a separate experiment; this repository does not reproduce its raw records.

## What it does

- Uses a fixed minimal shell-tool agent, with the same prompt/tools/configuration in all three conditions.
- Exports the task's exact base commit without `.git` or subsequent solution history.
- Changes only a declared documentation bundle, including explicitly declared symlinks.
- Executes agent shell calls in a disposable, network-disabled Bubblewrap namespace or Docker container.
- Keeps inference on the controller: the agent workspace cannot contact the model server, host files, Docker socket,
  hidden tests, gold patches, logs, or other attempts through a harness-provided mount.
- Scores in fresh isolated workspaces using only allowlisted source files and trusted original/hidden tests.
  Agent test edits are recorded but never substituted for trusted scoring tests.
- Records prompts, structured model responses, shell results, timestamps, token usage, terminations, source files,
  changed-file inventories, and separate acceptance/regression outcomes.
- Freezes a task-level randomized schedule, artifact hashes, code hashes, environment hashes or image IDs,
  and baseline/reference controls.
- Produces descriptive summaries with missingness and task-level paired success differences, plus a manual trace-review CSV.

This is a **custom controlled experiment**, not an official SWE-bench leaderboard submission. The scorer currently
supports curated **pytest-based** tasks with explicit node IDs. Other test frameworks and tasks requiring changes
to test/build configuration need an explicitly reviewed extension, not a silent relaxation of the allowlist.

## Requirements

Controller: Linux, Python >=3.9, Git, and Bubblewrap for the Docker-free backend. Docker Engine
remains optional for the original container backend.
GPU inference server: a working vLLM installation compatible with your CUDA/GPU environment.
There is **no paid API dependency**. Local inference still consumes allocated GPU resources.

The model has roughly 30B total parameters; “A3B” describes active parameters, not a 3B-sized weight download.
Choose GPU count/context length for the actual hardware. This repository does not assume your GPU layout or install
CUDA/vLLM automatically.

```bash
python3 -m venv /scr/yliu/cs5213/envs/controller
source /scr/yliu/cs5213/envs/controller/bin/activate
pip install -e .
python -m unittest discover -s tests -v
stale --help
```

To run the real-container integration tests after building the demo image:

```bash
docker build -f docker/demo.Dockerfile -t stale-demo:local .
STALE_DOCKER_INTEGRATION=1 python -m unittest discover -s tests -p 'test_docker.py' -v
```

Core harness code has no third-party Python runtime dependencies. Task environments need pytest
and task-specific dependencies. Dataset downloading optionally uses `pip install -e '.[data]'`.

## 1. Serve the first model

Resolve and record an **exact Hugging Face model commit SHA**, then run on the GPU host:

```bash
export MODEL_REVISION=<exact-40-character-model-commit>
export TENSOR_PARALLEL_SIZE=<your-GPU-count>
export MAX_MODEL_LEN=32768
bash scripts/serve_qwen.sh
```

The script binds to loopback and enables native structured tool calls. The current vLLM documentation uses
`qwen3_xml`; older versions may need `TOOL_CALL_PARSER=qwen3_coder`. Do not guess that the parser works:
the probe below must return a structured `shell` call. Keep the model checkpoint's own chat template.
If the controller is on another machine, use an SSH tunnel to the loopback service.

Copy `configs/qwen3-coder.example.json` to `study/qwen.json` (create `study/` first). Fill in the exact model revision,
actual vLLM version, and deployment record: GPU model/count, tensor parallelism, precision/quantization, context
length, tool parser, seed, prefix-cache policy, and server launch log. Never put credentials in JSON; an optional
token is read from `STALE_MODEL_API_KEY` and is not written into request logs.

```bash
stale probe --config study/qwen.json
```

The example uses the model card's sampling settings, but deliberately smaller generation limits as **calibration
defaults**, not a claim of optimal performance. Choose common time/context/output limits using separate calibration
tasks before freezing the main study. Context overflow is recorded; conversations are never silently truncated.
Input-token totals include cached input as reported; cached tokens are not added again. Missing usage stops the
attempt as an instrumentation error because the declared completion budget cannot then be monitored.

## 2. Run a synthetic calibration first

On Gandalf, the Docker-free configuration sets `sandbox_backend` to `bubblewrap`. For this
backend, each task's historical `image` field holds an absolute path to a dedicated local
Python environment containing pytest and task dependencies, without the target repository.
Put environments, model weights, logs and runs under `/scr/yliu/cs5213/`, outside this repo.
Bubblewrap mounts system libraries, that environment and one task workspace; user, PID and
network namespaces are fresh. The protocol hashes the environment. Memory is bounded by a
per-process virtual-address limit and CPUs by affinity, which are weaker than Docker's
aggregate cgroup limits. Report this distinction with results.

The commands below show the optional original Docker backend. For Bubblewrap, skip image
build and set the local environment path in the task manifest before freezing.

```bash
docker build -f docker/demo.Dockerfile -t stale-demo:local .
stale demo --output study/demo
stale freeze --tasks study/demo/tasks.json --config study/qwen.json \
  --phase calibration --output study/demo-protocol.lock.json
stale run --lock study/demo-protocol.lock.json --output runs/demo
stale summarize --runs runs/demo --output runs/demo-analysis
```

This deliberately tiny arithmetic bug checks pipeline wiring. Its old test command is **synthetic**.
Its six scheduled attempts are **not research results** and must not be pooled with the main study or R2 pilot.

## 3. Import and review real task candidates

Choose instance IDs from a pinned revision of
[SWE-bench Verified](https://huggingface.co/datasets/SWE-bench/SWE-bench_Verified) and put one ID per line in
`selected_ids.txt`. The harness does not choose tasks based on the model's treatment outcomes.

```bash
pip install -e '.[data]'
stale candidates --ids selected_ids.txt --dataset-revision <exact-dataset-commit> --output study/main
stale prepare-repos --tasks study/main/tasks.json
```

You can provide `--records snapshot.jsonl` to import an already downloaded dataset snapshot; retain its revision
provenance. Source mirrors and the gold/acceptance patches stay outside all agent workspaces.
Candidate records are **unapproved and incomplete** until reviewed. For every task:

1. Build a clean dependency-only local environment or Docker image for the required Python version. Preinstall exact dependencies,
   necessary console entry points and tools. Do not leave a repository copy, `.git` history, solutions, or evaluator
   artifacts anywhere inside the image. Do not bake/install a second copy of the target project into site-packages.
   Make imports resolve to `/workspace` or `/workspace/src`. The demo image illustrates the layout, not a universal
   SWE-bench environment. Official task images cannot be assumed clean for this isolation model.
2. Set `image` to the local environment path for Bubblewrap, or to the locally built Docker image.
   `freeze` records the environment hash or immutable image ID.
3. Review the explicit `source_paths` allowlist. It is a scoring boundary, **not** an automatic definition of
   necessary/unnecessary edits. Out-of-allowlist changes are retained for manual review but not transferred.
4. Convert/verify `acceptance_tests` and `regression_tests` as pytest paths/node IDs. Original benchmark labels can
   use different test frameworks and are not automatically valid pytest selectors. Exclude incompatible candidates.
5. Specify the documentation `files`, each with full matched `current`/`stale` text, or an internal `symlink`.
   Identify the exact invalid passage, base revision/environment, validation evidence, task relevance, and reviewer.
   Label controlled edits `synthetic`; `historical` requires an old commit and change evidence. See
   [docs/EXPERIMENT.md](EXPERIMENT.md).
6. Set `approved: true` only after that review. Reject build-input confounds and record exclusions.

`freeze` runs each task's baseline under **all three conditions**, plus its reference fix under current guidance.
The baseline must have failing acceptance **assertions** with no collection errors and passing regression tests.
The reference must pass both suites with consistent test counts. Validation logs are retained beside the lock.

## 4. Freeze and collect the main study

Main phase enforces the proposal's **18 tasks / 3 repositories / 108 attempts**, or its predeclared
**12 tasks / 3 repositories / 72 attempts** fallback, with equal task counts and two repetitions per condition.
Record the fallback reason before collecting treatment outcomes. Synthetic calibration/pilot tasks are excluded.

```bash
stale freeze --tasks study/main/tasks.json --config study/qwen.json \
  --phase main --output study/main-protocol.lock.json
stale run --lock study/main-protocol.lock.json --output runs/main
stale summarize --runs runs/main --output runs/main-analysis-v1
```

Only one attempt runs at a time. `--max-attempts 1` permits an operational pause without changing the frozen schedule;
it is not permission to select outcomes. Re-running `stale run` skips already recorded attempts and resumes missing
ones. Infrastructure errors are preserved and stop collection; no automatic model-call retry or success-based rerun
occurs. After reviewing a partial interruption, retain the partial directory and document its resolution separately.
Do not delete records to obtain a fresh attempt. A process killed before cleanup can leave a `.collecting` marker;
remove that marker only after checking no collector is still active and retaining the interruption record.

The lock includes absolute local artifact paths, so create it on the actual controller. Keep all source mirrors and
scoring patches unchanged. Editing harness code after freeze invalidates the lock. Calibration/protocol retries
should use new names, preserving failed validation logs.

## Outputs and interpretation

Each attempt has `trace.jsonl`, `result.json`, trusted `scoring.json`, candidate source files, and changed-file
inventories. Time to termination is measured separately from provisioning/scoring time. Timeouts, output/step/context
limits, and agent protocol errors are repair failures even if a partial patch later passes tests. Service/setup/
instrumentation errors remain separate missing observations, never zero-success fabricated runs.

Derived output includes `attempts.csv`, `summary.json`, and a blank `trace_review.csv` for human evidence coding.
Missing scheduled attempts stay visible; paired success differences require both repetitions for both conditions.
Do not infer documentary harm from a nonzero diagnostic command or call an edit unnecessary just because it falls
outside the source allowlist. Inspect exact trace events for exposure, adoption, error, and recovery. There is no
automatic causal classifier and no significance claim in this first version.

Raw data are ignored by Git by default. Review local paths and logs before sharing. Containers provide practical
isolation for this experiment, not a formal guarantee against adversarial code or kernel vulnerabilities.

## Verified references for implementation

- [Qwen model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- [vLLM tool calling](https://docs.vllm.ai/en/latest/features/tool_calling/#qwen3-coder-models-qwen3_xml)
- [SWE-bench data schema](https://www.swebench.com/SWE-bench/guides/datasets/)

No GPU results or paper conclusions should be inferred from the CPU tests in this repository.
