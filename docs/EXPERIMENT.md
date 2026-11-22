# Experiment protocol and treatment review

Research questions remain the proposal's RQ1 (repair success) and RQ2 (execution resources and failure behavior).
Staleness is defined relative to the task's pinned revision and declared environment, not document age.

## Deadline scope revision, 2026-11-21

For the next-day course submission, the user selected a separate exploratory Qwen study of
three repositories, one eligible task each, three documentation conditions and two repetitions
(18 scheduled attempts). This is a disclosed scope revision from the planned 18-task main
study and its 12-task resource fallback. It keeps the research questions, treatment contrast,
paired task unit and two repetitions, but provides only three comparison units. The historical
R2 Codex pilot and Qwen calibration remain outside these 18 attempts. Selection and exclusion
records must be written before exploratory treatment outcomes are seen.

## Inclusion record

For each candidate, retain the benchmark revision/instance, source base SHA, clean dependency image or local environment recipe,
test selectors, baseline/reference controls, exact changed passages, and source file allowlist.
Keep a separate exclusions ledger with reasons such as environment failure, missing task-relevant guidance,
unsupported test framework, ambiguous intended behavior, or document removal affecting packaging.
Freeze eligibility before the main model sees treatment variants. Do not select candidates because stale guidance
causes a desired failure. A 12-task study must disclose use of the proposal's resource fallback.

## Documentation label

- **Current:** guidance is verified for the historical base revision and full prepared environment.
- **Historical stale:** the passage was applicable previously and a documented evolution event made it invalid.
- **Synthetic stale:** a controlled edit simulates obsolete guidance; it does not establish natural prevalence.
- **Absent:** only the declared bundle is removed, including declared symlinks; retained documents/source/tests
  remain available. Conclusions concern the selected bundle, not the absence of all repository knowledge.

For every passage, record a reproducible check or version-history link establishing the mismatch and a short reason
the passage is relevant to the selected task. Old-but-valid text, explicitly historical notes, missing local dependencies,
and buggy code violating a correct specification are not automatically stale documentation.
Other prose should match between current and stale. Avoid solution hints or multiple simultaneous mismatch mechanisms
unless declared as part of the treatment. Matched current documents may be normalized for an offline environment,
but that normalization and synthetic provenance must be disclosed.

## Model and agent

First model is Qwen3-Coder-30B-A3B-Instruct. Main-study weights, tokenizer revision, sampling settings, precision,
vLLM/tool parser version, context/output limits, GPU hardware, cache policy and controller configuration must be
recorded. Do not use Codex's R2 results as additional repetitions of this model. Both the model and the fixed shell
agent define the tested configuration. Comparisons to R2 are descriptive because the model/framework differ.

The model is not told its condition and is not forced to read or obey documentation. Fresh conversations and isolated
workspaces prevent cross-attempt memory. A separate calibration establishes common resource limits. The example
config's 600 seconds, 40 steps, and completion budgets are starting values, not a frozen scientific choice.
Account for HTTP inference time as agent time. Report all declared limits and their effects.

## Evidence coding

Complete `trace_review.csv` with event references, reviewer, and uncertainty. Suggested categories:

1. No observed passage exposure.
2. Passage exposed, no observed adoption.
3. Obsolete action adopted, visible error, then recovery.
4. Obsolete action adopted without successful recovery.
5. Other/uncertain (explain).

Reading followed by a different command does not prove the model recognized staleness. Recovery requires observable
error and subsequent corrective action. A trace link between the consulted passage and action is necessary before
calling it documentation-related. Nonzero shell results include useful diagnostics and original bug reproduction.
Report how many cases had an independent second reviewer; do not imply agreement checks that were not performed.

## Analysis scope

Tasks are paired comparison units. Two repetitions produce coarse 0/0.5/1 success proportions, not independent
task samples. Report condition counts, missingness, terminations, task-level differences and per-repository patterns.
Keep failures/timeouts visible in cost summaries. Separate time-to-termination from success-only time and do not
convert tokens to monetary cost without actual evidence. A zero observed difference is not an equivalence finding.
Exposure/adoption are post-treatment variables: subgroup comparisons are descriptive.

The first implementation exports aggregate descriptive summaries and paired success differences. Repository-specific
tables, paired resource distributions and any exploratory intervals should be added to the analysis after the protocol
is specified; they are not silently inferred by the current script. Never count simulated test fixtures as pilot or
main-study data.
