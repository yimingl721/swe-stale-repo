# Guide-in-prompt scale-up (post-hoc, 2026-12-09)

Written before any outcome of this scale-up was collected.

**Why.** The guide-in-prompt extension (docs/EXPOSURE_EXTENSION.md) is the only setting in
which the guide text reaches the model, but it has two attempts per task and condition.
A same-seed comparison of the repository-only runs showed that attempts with identical
inputs diverge after two to five steps, so two attempts per cell cannot separate a
condition effect from run-to-run variation. This scale-up repeats the guide-in-prompt
schedule to get 20 attempts per task, condition, and model.

**Only change.** Ten new 18-attempt schedules per model, each frozen separately with its
own schedule seed (20261210 to 20261219). The harness, tasks, guides, prompts, limits,
sampling settings, model revisions, and `guide_in_prompt: true` are the same as in the
first exposure extension. The harness still requires two repetitions per schedule, so
the larger sample comes from more schedules and no code changes. Qwen3-Coder-30B runs on
GPU 6 and Devstral Small 1.1 on GPU 7, one server per model with TP=1.

**Deviation (recorded 2026-12-10, before analysis).** The plan first said both models run on
GPU 6 in sequence; GPU 7 became free before launch, so the models ran in parallel on GPUs 6 and 7.
Nothing else changed.

**Analysis (fixed now).** Per model, pooled over the ten new schedules only (the first
exposure extension is reported separately and not pooled):

1. Strict success per task and condition, out of 20.
2. Stale versus current success on each task with a two-sided Fisher exact test, per
   model. Requests and Xarray may stay at zero successes; we report them anyway.
3. Stale attempts: how many ran `python -m nose`, how many of those errored, how many
   later ran a successful pytest command, and how many shell calls that took.
4. Termination types and median shell calls, agent seconds, and prompt tokens per condition.

The scale-up is post-hoc and uses the same three tasks, so it addresses run-to-run
variation only. It does not address the small number of tasks.
