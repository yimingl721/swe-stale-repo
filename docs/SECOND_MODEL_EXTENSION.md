# Post-hoc second-model extension (declared before collection)

This extension keeps the fixed RQ1/RQ2 and the current, synthetic-stale, and absent
`TESTING.md` conditions. It evaluates `mistralai/Devstral-Small-2507` separately from
the primary Qwen3 18 attempts, Qwen3 stochastic replications, the R2 Codex pilot, and
all calibrations. It was requested after the Qwen3 results were known, so its outcomes
are post-hoc sensitivity evidence, not extra primary repetitions.

## Eligibility and setup

- Use pinned model revision `bd165ab26cebbcc2eea2c4ecbfc07f3ac42b3c39`.
- Use self-hosted vLLM 0.29.0 with BF16 weights, two authorized GPUs, a 32,768-token
  context, Mistral tokenizer/config/weight formats, and the native `mistral` tool
  parser. The tool probe must return a structured `shell` call.
- Verify end-to-end tool use on the separate synthetic calibration fixture, then run
  the preselected Requests 5414 real-task calibration. Neither task enters the
  three-repository comparison. Qwen2.5-Coder-32B-Instruct was screened first but
  excluded because it failed the synthetic shell-tool calibration; retain its records.
- Use the same Requests 6028, Xarray 3677, and Flask 5014 task manifest, source
  allowlists, trusted tests, document bytes, Python environments, and Bubblewrap
  isolation as the Qwen3 exploratory study. The agent prompt and shell interface
  are the same. Devstral sampling uses temperature 0.15 as in its model card;
  top-p 0.8, top-k 20, and repetition penalty 1.05 remain recorded in its config.

## Collection and analysis

- Freeze a new protocol after calibration, with the same schedule seed `20261119`,
  two repetitions per task and condition, and exactly 18 attempts. Freeze and run
  against the completed model service; do not alter Qwen3 locks or raw records.
- Retain the shared limits: 600 seconds per attempt, 60 agent steps, 60 seconds per
  shell call, 2,048 completion tokens per model call, 16,384 total completion
  tokens, and the declared Bubblewrap CPU/memory constraints. These are fixed
  before Devstral treatment outcomes, even if calibration fails the hard task.
- Strict success requires normal agent completion and both trusted test suites.
  Report all scheduled attempts, infrastructure errors, and terminations. Report
  success by task/condition and descriptive medians of time, prompt and completion
  tokens, and nonzero shell calls. Keep task-level pairs as comparison units.
- Manually inspect trace evidence for guide passage exposure, filename-only
  listings, obsolete-command adoption, error, and recovery. A failed shell
  command is not automatically documentation-caused. Do not label all
  out-of-allowlist files unnecessary.
- Describe cross-model patterns as observations of two configured agent systems.
  The different model families, tokenizer/parser implementations, and sampling
  temperature prevent a pure weights-only causal comparison. Do not pool
  Devstral attempts into the primary Qwen3 denominator or claim population
  significance from three tasks.
