# Stale Repository Documentation and Coding Agent Performance

Replication package for the paper *Stale Repository Documentation and Coding Agent Performance: An Exploratory Controlled Study*.
Kepeng Zhou, Yiming Liu, Xu Wu. CS 5213, University of Oklahoma, December 2026.

This repository holds the code, the task definitions and guides (our instruments), the frozen
protocols, and every recorded attempt behind the paper (828 attempts). There are two ways to use it.

## A. Recheck the paper's numbers from the recorded attempts (about one minute)

Needs Python 3.9 or newer. No GPU, model, or network is needed.

```bash
bash verify_tables.sh
```

The script rebuilds the per-attempt tables from the raw `result.json` and `trace.jsonl` files
and prints the success counts for all six runs and the trace-review counts. Expected output:

| Run | Paper | current | stale | absent |
| --- | --- | --- | --- | --- |
| Primary Qwen3 run | Table 8 | 2/6 | 0/6 | 1/6 |
| Qwen3 replication, GPU 5 | Table 10 | 2/6 | 0/6 | 1/6 |
| Qwen3 replication, GPU 4 | Table 10 | 0/6 | 0/6 | 0/6 |
| Devstral extension | Table 10 | 2/6 | 2/6 | 2/6 |
| Guide in prompt, Qwen3 | Table 11 | 1/6 | 0/6 | 1/6 |
| Guide in prompt, Devstral | Table 11 | 2/6 | 1/6 | 1/6 |

Guide in prompt, stale condition: 3 Qwen3 and 4 Devstral attempts ran `python -m nose` (7 of 12),
all 7 got the missing-module error, and 2 + 4 = 6 then ran pytest successfully.

The script then checks the post-hoc studies with the guide in the prompt, which form the paper's
main analysis (Sections 5.1 and 5.2; Tables 4 to 7): 20 attempts per cell on the three original tasks and 10 per cell on six
added Xarray tasks. Expected success counts (current / stale / absent):

| Study | Model | Task | current | stale | absent | Fisher p |
| --- | --- | --- | --- | --- | --- | --- |
| Scale-up | Qwen3 | Flask | 6/20 | 13/20 | 12/20 | 0.056 |
| Scale-up | Devstral | Flask | 5/20 | 9/20 | 14/20 | 0.32 |
| Scale-up | both | Requests, Xarray-3677 | 0/20 | 0/20 | 0/20 | 1 |
| Six tasks | Qwen3 | total | 24/60 | 32/60 | 32/60 | per task |
| Six tasks | Devstral | total | 21/60 | 27/60 | 21/60 | per task |

Table 4 of the paper combines the first guide-in-prompt runs with the scale-up (22 per cell): Flask
current/stale/absent 7/13/13 for Qwen3 (Fisher p 0.13) and 7/10/15 for Devstral (p 0.54).

Stale attempts that ran `nose` / then ran pytest successfully: 14/8 and 44/43 in the scale-up,
8/7 and 41/39 on the six tasks (Qwen3 and Devstral). The plans for these studies, written before
their data were collected, are `docs/EXPOSURE_SCALEUP.md` and `docs/TASK_EXTENSION.md`;
the task-selection script is `scripts/build_candidates.py`, and its manifest is
`data/newtasks/candidates/tasks.json`. Each schedule directory holds its `config.json`, frozen
`lock.json`, and one directory per attempt.

## B. Rerun the experiment

Needs a Linux machine with Bubblewrap, a GPU that can serve a 30B model with vLLM, and network
access to download the models and the dataset. Model sampling is not deterministic, so a rerun
gives new attempts whose counts can differ from ours (our own replications differed; see Section 5.3).

1. Install the controller: `python3 -m venv env && source env/bin/activate && pip install -e '.[data]'`,
   then `python -m unittest discover -s tests -v`.
2. Serve the model: `bash scripts/serve_qwen.sh` (Qwen/Qwen3-Coder-30B-A3B-Instruct, revision
   `b2cff646eb4bb1d68355c01b18ae02e7cf42d120`, vLLM 0.29.0) or `bash scripts/serve_devstral.sh`.
   The exact settings we used are in `data/primary/qwen-exploratory.json` and
   `data/devstral/exploratory-config.json`. Check the tool wiring with `stale probe --config <config>`.
3. Get the tasks. `data/primary/selected_ids.txt` lists the three SWE-bench Verified instance IDs.
   `data/primary/candidates/tasks.json` is our reviewed task manifest; it contains the full text of the
   current and stale `TESTING.md` guides, the scored source file, and the acceptance and regression
   test selectors. `stale prepare-repos --tasks <tasks.json>` clones the source repositories.
4. Build one Python 3.10 environment per task from `data/primary/*-environment-freeze.txt`
   (pytest plus the task's dependencies, without the target package) and set its path in the
   `image` field of `tasks.json`.
5. Freeze and run: `stale freeze --tasks tasks.json --config qwen.json --phase pilot --output my.lock.json`,
   `stale run --lock my.lock.json --output my-runs`, `stale summarize --runs my-runs --output my-analysis`.
   `freeze` reruns the baseline and reference checks under all three conditions before any attempt.
6. Code the traces with `data/primary/review_traces.py` (repository-only runs) or
   `data/exposure/review_exposure.py` (guide-in-prompt runs).

`docs/CONTROLLER.md` and `docs/` describe every step in more detail, including the plan for the
guide-in-prompt extension (`docs/EXPOSURE_EXTENSION.md`), which we wrote before running it.

## Contents

| Path | What it is |
| --- | --- |
| `src/stale/`, `tests/`, `scripts/`, `configs/`, `docker/` | Controller, sandbox, scorer, unit tests, serving scripts, example configs |
| `analysis/` | Scripts for the guide-in-prompt analyses (Tables 4 to 7) and the post-hoc statistics |
| `docs/` | Study plans written before each study, the controller guide (`docs/CONTROLLER.md`), and recorded deviations |
| `data/primary/` | Primary Qwen3 run: task selection made before any outcome, task manifest with guides, environment lists, guide preflight checks, frozen protocol and its validation log, 18 raw attempts, analysis, trace review |
| `data/qwen-replication-gpu4/`, `data/qwen-replication-gpu5/` | The two post-hoc Qwen3 replications |
| `data/devstral/` | Devstral Small 1.1 extension: config, protocol, 18 raw attempts, analysis, trace review |
| `data/exposure/` | First guide-in-prompt runs for both models: protocols, 36 raw attempts, analysis, review script and its output |
| `data/scaleup/` | Guide-in-prompt scale-up on the three original tasks: 20 attempts per cell per model, one folder per schedule |
| `data/newtasks/` | Six added Xarray tasks: task-selection manifest and 10 attempts per cell per model |
| `verify_tables.sh` | Rebuilds the tables from the raw attempts |

Each attempt folder has `result.json` (outcome, time, tokens), `trace.jsonl` (prompt, every model
response, every shell command with its output and exit code), `scoring.json` (acceptance and
regression results in a fresh workspace), the candidate source file, and the list of changed files.

## Notes

- The lock files and traces contain absolute paths from our machine (`/scr/yliu/cs5213/...`). They are
  kept unchanged so that the recorded checksums stay valid. A rerun creates its own lock file.
- `data/primary/candidates/private/` holds the reference patch and acceptance test patch of each task,
  copied from the public SWE-bench Verified dataset. "Private" means hidden from the agent.
- Issue text and source snippets in the traces come from Requests (Apache-2.0), Xarray (Apache-2.0),
  and Flask (BSD-3-Clause) and from SWE-bench Verified.
- The R2 Codex pilot is a separate earlier experiment; its records are not in this package.
- Model weights (about 60 GB per model) are not included; the scripts download them from Hugging Face.
- `HANDOFF.md` and `AGENTS.md` are our working notes from the project; they are not needed to use the package.
