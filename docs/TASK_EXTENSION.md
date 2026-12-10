# Task extension: six more Xarray issues (post-hoc, 2026-12-09)

Written before any agent attempt on these tasks.

**Why.** The study has three tasks, and two of them (Requests, Xarray-3677) had no
success in any condition, so only one task informs RQ1. SWE-bench Verified builds all
Xarray 0.12-series instances with one environment specification, which is the
specification of our frozen `xarray-exploratory` environment. We can therefore add
Xarray issues without installing anything.

**Task selection (fixed before any attempt).** Candidates were the four Xarray 0.12
instances labelled "<15 min fix" with a single-file reference patch (4075, 4094, 4356,
4629) and three single-file instances labelled "15 min - 1 hour" (3151, 4966, 4695).
A task is used if it passes the same controls as `stale freeze`: acceptance tests fail on
the base commit by assertion, regression tests pass, and the reference patch passes both,
under all three guide conditions. Instance 4356 was dropped because its test file did not
run in this environment. The six remaining tasks are all used; none was dropped for any
other reason.

**Test and guide selection (fixed rule, artifacts/newtasks/build_candidates.py).**
Acceptance tests are all FAIL_TO_PASS tests. Regression tests are the first five
PASS_TO_PASS tests in the acceptance test's file that pass on the base commit. The guide
selector is the next passing test, from the acceptance test's class when there is one.
The guide text is the same template as in the three original tasks; the stale version
replaces `pytest` with `nose`. Preflight: every current command exits 0, every stale
command exits 1 with "No module named nose".

**Design.** Guide-in-prompt setting only (the only setting where the guide reaches the
model). Five 36-attempt schedules per model (seeds 20261221 to 20261225), so ten attempts
per task and condition for Qwen3-Coder-30B and for Devstral Small 1.1. Harness, prompts,
limits, and sampling are unchanged. Qwen3 runs on GPU 6; Devstral runs on GPUs 6 and 7.

**Analysis (fixed now).** Per model and task: strict success per condition out of 10.
Across the six tasks: the number of tasks where stale success is lower than, equal to, or
higher than current success, and pooled counts as a description. Stale attempts: ran
nose, errored, recovered, calls to recovery, as before. Not pooled with the three
original tasks or with any earlier schedule.

**Limits that remain.** All six tasks come from one repository, so the extension adds
tasks but not repositories. The selection favours short single-file fixes.

**Deviation (recorded 2026-12-10 01:40, before analysis).** Devstral took 4 to 5 minutes per Xarray
attempt, so the planned sequential queues would have finished after 09:00. At 01:40, with Devstral
schedules 01 and 04 in progress, the queue wrappers were replaced by two lanes per GPU
(`lane.sh`). Each lane sends requests to the same vLLM server, so two schedules run concurrently
on each GPU: GPU 6 runs 04 and 05, GPU 7 runs 01 then 02, plus 03. Schedules, seeds, configs, and
the analysis are unchanged. Concurrent batching can change floating-point results, which adds to
the GPU nondeterminism we already document.
At 01:45 schedule 02 was moved from GPU 7 to GPU 6, where it starts after schedule 04 finishes, so both GPUs finish at about the same time.
