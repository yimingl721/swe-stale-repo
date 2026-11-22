# Guide-in-prompt exposure extension (post-hoc, 2026-11-22)

Written before any outcome of this extension was collected.

**Why.** In all four earlier schedules (Qwen3 primary, two Qwen3 replications, Devstral),
no documentation-present attempt exposed the `TESTING.md` text to the model, so the
stale-command mechanism of RQ2 could not be observed. This extension guarantees
exposure; it asks how the agent behaves *after* seeing current or stale guidance.

**Only change.** Config flag `guide_in_prompt: true`. For current and stale attempts the
controller appends the condition's `TESTING.md` text to the issue prompt
(`stale.runner.problem_text`, fixed wording "Repository documentation file `TESTING.md`:"
followed by the file in a code block). The absent condition gets the unchanged issue
prompt. The workspace treatment (file present/absent) is unchanged. Tasks, environments,
trusted tests, source allowlists, limits, sampling, schedule seed 20261119, and system
prompt are identical to the earlier schedules.

**Systems.** Qwen3-Coder-30B-A3B (GPU 4, TP1, as before) and Devstral Small 1.1
(GPU 5, TP1; earlier Devstral used TP2 on GPUs 4+5, changed so both run concurrently).
Each is a separately frozen 18-attempt schedule; nothing is pooled with earlier schedules.

**Analysis (fixed now).** Strict success per condition and task; median agent seconds and
prompt tokens; trace coding as before: exposure is now by construction, so code
*adoption* (stale: any shell call running `python -m nose`; current: the guide's pytest
selector), *obsolete-command error* (missing nose module), and *recovery* (a later
successful pytest/test command after that error). Descriptive only, no significance test.
