# Gandalf Codex handoff

This is the durable research context from the ChatGPT conversation. It hands over the
project's decisions and state, not the original chat/session database or login credentials.

## R6 restructure (main result first): 2026-12-10 ~11:00

User asked to lead with the large guide-in-prompt result, not the 2-per-cell run. The guide-in-prompt
runs on the original 3 tasks are now combined (first 2-per-cell runs + scale-up = 22 per cell; this was decided after
the scale-up, is stated in Section 3.3, and Section 5.4 shows the parts separately; `analysis/pooled_prompt.py`).
Flask current/stale/absent: Qwen3 7/13/13 (p 0.13), Devstral 7/10/15 (p 0.54). Over all guide-in-prompt
studies, 114 of 252 stale attempts ran nose and 103 recovered (Devstral 89 ran, 86 recovered; Qwen3 25 ran, 17 recovered).
- Paper `artifacts/paper/manuscript-r6-10p.md` is built by `artifacts/paper/r6/make_r6.py` from r5 (+ r4 line 138).
  New Table 1 lists the six studies. Section 5.1 is RQ1 with the guide in the prompt (Tables 4-5); 5.2 is RQ2 adoption,
  recovery, and cost (Tables 6-7); 5.3 is the side finding that the repo guide was never read; 5.4 is the side
  finding that 2 per cell is too few; 5.5 covers endings and scoring. Overleaf `research.tex` SHA-256 prefix
  `3dea90eea19f7158` (hash-checked), 10 pages, 0 errors/overfull/warnings. Submit the Overleaf PDF.
- Deck: 9 slides in the order design, main result, behavior, trace, side findings, takeaways; script
  877 words, about 7 min 15 s. `build_deck.v4.js` is the previous order.
- 12:10 addition: a new slide 2, "Testing guides help agents, and they can go stale", with evidence from
  agents.md (60k+ projects; agents run the listed tests), Chatlatanagulchai et al. arXiv 2511.12884 (v2 abstract:
  75.9% of labeled Claude Code context files describe test procedures), and Tan et al. [1] (most of 3,000+ projects
  had an outdated reference). The same evidence was added to the paper intro as refs [12]-[14] (plus Lulla et al.
  arXiv 2601.20404). Overleaf SHA-256 prefix `9b6d120afd800372`, 10 pages, 0 errors. Deck: 10 slides, 470 s.
- Package zip was rebuilt (64 MB): `verify_tables.sh` also prints the 22-per-cell table, and the README
  section and table references now match R6.

## R5 final paper, slides, and package after the overnight studies: 2026-12-10

Overnight post-hoc studies (plans `docs/EXPOSURE_SCALEUP.md`, `docs/TASK_EXTENSION.md`, both
committed before data; deviations recorded in them) finished with 720/720 attempts scored.
Analysis: `analysis/analyze_extensions.py` and `analysis/extra_stats.py`, outputs in
`/scr/yliu/cs5213/artifacts/analysis-1210/`. Main result: with the guide in the prompt and 20
attempts per cell, Flask success was current/stale/absent 6/13/12 (Qwen3, Fisher p 0.056) and
5/9/14 (Devstral, p 0.32). On six added Xarray tasks (10 per cell), the pooled counts were
24/32/32 and 21/27/21. Across the 18 task-model comparisons, stale was higher in 9, equal in 8,
and lower in 1; none was significant. 107 of 240 stale attempts ran nose, and 97 then ran pytest.
The 54 same-seed pairs in the repository-only Qwen3 runs all diverged, at shell calls 2 to 7.

- Paper: `artifacts/paper/manuscript-r5-10p.md` (built from r4 by `artifacts/paper/r5/make_r5.py`
  plus later edits). The story is now that the first gap was noise and stale guidance did no harm.
  It adds Sections 5.9 to 5.11 (Tables 8 to 10) and two refs (Kapoor et al.; Miller), and rewrites
  the abstract, discussion, threats, and conclusion. Overleaf `research.tex` was re-uploaded
  (SHA-256 prefix `1860dd7b31e48010`, hash-checked in the editor). It compiles to 10 pages with
  0 errors. The Overleaf PDF is the one to submit.
- Slides: `artifacts/presentation/stale-docs-7min.pptx`, 10 slides with a new results slide 9.
  `talk-script.md` has 946 words, planned for 7 min 45 s. Previous script: `build_deck.v3.js`.
- Replication package: `artifacts/replication-package/stale-docs-replication.zip` (64 MB, 828
  attempts). `verify_tables.sh` also checks Sections 5.9 to 5.11; a clean-copy run matched the
  paper. The R4 zip was kept as `stale-docs-replication.r4.zip`.

## Guaranteed-exposure extension and final R3 paper: 2026-11-22 CST

Because no earlier schedule exposed `TESTING.md`, a post-hoc extension appended the
condition's guide text to the issue prompt (`guide_in_prompt: true`; plan written before
collection in `docs/EXPOSURE_EXTENSION.md`, code commit `f86635d`). Everything else matched
the earlier schedules; Devstral used TP1 on GPU 5 (Qwen3 TP1 on GPU 4) so both ran
concurrently. Both 18-attempt schedules scored 18/18 with zero infrastructure errors.
Protocol SHA-256: Qwen3 `33422d6e5613c123cca5a9b854b9d29d3f9d7493dae1d04e54793c1d4b42b5c0`,
Devstral `d71b5561a4ecbdb1b0b0ee036be2fee471401594412760ccbea469cea2597844`.

| System | Current | Stale | Absent | Stale ran `nose` | Recovered to pytest |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | 1/6 | 0/6 | 1/6 | 3/6 | 2/3 |
| Devstral | 2/6 | 1/6 | 1/6 | 4/6 | 4/4 |

Every `python -m nose` call failed with "No module named nose". Qwen3 Flask/Xarray and
Devstral Flask recovered on the next call; Devstral Requests tried offline pip installs and
recovered after 4-5 calls; one Qwen3 Requests attempt ran no further tests. No stale attempt
ended at the obsolete command. Records, locks, logs, analyses, and trace coding
(`review_exposure.py`, `*-exposure-review.json`) are in `/scr/yliu/cs5213/artifacts/exposure/`.
Servers were stopped; GPUs 4 and 5 were back to 2 MiB.

**Final R3 paper** (adds Section 5.6 and Table 6, revises abstract, discussion, threats and
RQ answers; Table 5 of the r3 draft folded into text): source
`/scr/yliu/cs5213/artifacts/paper/manuscript-r3-exposure.md`, DOCX
`stale-documentation-r3-exposure.docx`, PDF `stale-documentation-r3-exposure.pdf`
(10 US Letter pages, SHA-256
`0e152e4672c3c23c962abbd71c80faf45f40374d68f724d8dab5886b64baeb50`). Earlier PDFs are kept.
Overleaf is still not synchronized.

## R3 submission revision: 2026-11-22 CST

Against the R3 rubric (complete draft 3 pts; results answer RQs 2 pts), two paragraphs
were added to a copy of the two-model manuscript; the earlier files are unchanged.
(1) "Changes since R2" at the start of Section 3: 18-task/108-attempt plan (12-task
fallback) reduced pre-outcome to 3 tasks/18 attempts for the deadline; Codex to
self-hosted open-weight models (no paid budget); `CONTRIBUTING.md`/`setup.py test` to
task-focused `TESTING.md`/`python -m nose`; python-dotenv to SWE-bench Verified scoring.
(2) Explicit "Answer to RQ1" / "Answer to RQ2" paragraphs in the Conclusion; the old
summary sentences there were removed to stay at 10 pages. Files:
`/scr/yliu/cs5213/artifacts/paper/manuscript-two-model-r3.md`,
`stale-documentation-two-model-r3.docx`, and `stale-documentation-two-model-r3.pdf`
(10 US Letter pages, SHA-256
`3e8e4686e800730b9b657406235c36fc9a00e36aec3de9234644a2ae5fb1e9e5`). Overleaf is
still not synchronized.

## Final two-model submission checkpoint: 2026-11-22 CST

The user requested a second model if time permitted. A separately frozen **post-hoc
Devstral Small 1.1 extension completed all 18 scheduled attempts** on the same three
tasks and three document conditions. It is not pooled with the primary Qwen3 18, the
two Qwen3 post-hoc 18-attempt replications, any calibration, or the R2 Codex pilot.
The extension was predeclared in `docs/SECOND_MODEL_EXTENSION.md` before any of its
three-repository outcomes. Its pinned model revision is
`bd165ab26cebbcc2eea2c4ecbfc07f3ac42b3c39`; vLLM 0.29.0 used BF16, tensor
parallelism 2 on GPUs 4 and 5, 32,768 context, the native Mistral tool parser, and
temperature 0.15. The separate synthetic tool-use calibration passed 6/6, and the
independent real Requests 5414 calibration v2 scored 0/6 with no infrastructure
errors. Devstral's 18-attempt protocol SHA-256 is
`f3622902357c85e39991181e0d51a13b5c9e1bf2b62ceb87dd27d13a6460d444`.

| Condition | Strict success | Median agent seconds | Median prompt tokens |
| --- | ---: | ---: | ---: |
| Current | 2/6 | 94.1 | 172,782.5 |
| Stale | 2/6 | 114.2 | 272,537 |
| Absent | 2/6 | 56.3 | 150,960.5 |

All six Devstral successes were Flask attempts. Requests and Xarray scored 0/6 each
across conditions. All 18 attempts received trusted scoring with zero infrastructure
errors and no missing usage; terminations were 8 completed, 8 model tool-call
`protocol_error`, and 2 `context_limit`. Trace review found **0/12 guide-passage
exposures** in document-present attempts, four Requests listings of only the
`TESTING.md` filename, and **0/6 executions of `python -m nose`** in stale attempts.
Two Requests attempts edited `requests/adapters.py` outside the scored
`requests/utils.py` allowlist; five Xarray attempts edited `xarray/core/merge.py`
outside scored `xarray/core/dataset.py`. Their validity was not established. The
cross-system contrast includes different parser, GPU layout, and sampling settings;
it is not an isolated comparison of model weights. None of the 48 document-present
attempts across the four new schedules exposed guide text, and none of the 24 stale
attempts executed the obsolete command. These event counts are an audit summary,
not a pooled success estimate or evidence of stale-command harm.

Devstral configuration, lock, and records:
`/scr/yliu/cs5213/artifacts/second-model-devstral/exploratory-config.json`,
`exploratory.lock.json`, `exploratory-runs/`, and `extension-v2.log` in the same
artifact directory. Analysis and independently inspectable trace labels:
`/scr/yliu/cs5213/artifacts/second-model-devstral/exploratory-analysis/summary.json`,
`attempts.csv`, `trace_review.csv`, and `trace-review-evidence.json`. Model weights
are under `/scr/yliu/cs5213/artifacts/models/devstral-small-2507/`. The first
Devstral calibration, its stopped four attempts, the re-frozen v2 six attempts,
and the excluded Qwen2.5 interface calibrations remain in their respective artifact
directories and are not paper results.

The **final two-model course paper is 10 US Letter pages**. Source:
`/scr/yliu/cs5213/artifacts/paper/manuscript-two-model-10page.md`; editable DOCX:
`/scr/yliu/cs5213/artifacts/paper/stale-documentation-two-model-10page.docx`;
submission PDF:
`/scr/yliu/cs5213/artifacts/paper/stale-documentation-two-model-10page.pdf`
(SHA-256 `6c987956bbde974e1b00492f57c92fe82385da4c0860a21cbc080c7470d08d86`).
The PDF was regenerated from the manuscript and checked with `pdfinfo` and
`pdftotext`; its last reference appears on page 10. The original Qwen3-only
10-page manuscript, DOCX, and PDF are preserved under distinct filenames in
`artifacts/paper/`. No paper was uploaded to Google Docs or Overleaf.
The Devstral collector and service tmux sessions have exited; GPUs 4 and 5 each
showed 2 MiB used after completion. No CS 5213 GPU job is still running.

## Archived second-model setup checkpoint: 2026-11-21 23:27 CST

The user requested a second model if time permits. We chose
`Qwen/Qwen2.5-Coder-32B-Instruct` as a separately labeled **post-hoc model extension**,
not another repetition of Qwen3 or the R2 Codex pilot. The pinned Hugging Face revision is
`381fc969f78efac66bc87ff7ddeadb7e73c218a7` (65,539,412,723 bytes in the repository
metadata). Its weights are downloading to
`/scr/yliu/cs5213/artifacts/models/qwen2.5-coder-32b-instruct/` in detached tmux
`cs5213-second-download`; log:
`/scr/yliu/cs5213/artifacts/second-model/download.log`. The download completed with
all 14 weight shards. Service `cs5213-qwen25-server` now uses authorized GPUs 4 and 5,
BF16, tensor parallel 2, 32,768-token context, vLLM 0.29.0, and the documented Hermes
tool parser on loopback port 18767; server log:
`/scr/yliu/cs5213/artifacts/second-model/server.log`.
Hermes returned the model's valid shell-call JSON as plain assistant text in six probe
seeds. The controller now has a model-specific, opt-in, strict bare-JSON shell-call
adapter; it accepts only a complete `shell` call with a nonempty `command`, and the
original Qwen3 protocols remain untouched. Real `/v1/models` and structured shell
probe passed; raw response is in
`/scr/yliu/cs5213/artifacts/second-model/tool-probe.json`. The 28-test controller
suite passed with four environment-dependent skips. Prepared local configs are
`/scr/yliu/cs5213/artifacts/second-model/calibration-config.json` and
`exploratory-config.json`; they retain the Qwen3 sampling settings and use the same
test environments and task definitions. The separate Requests 5414 calibration
protocol is frozen at SHA-256
`4962735c2a4f2f20b4c272685b75ec54f10b8b2d4302536faea2409d065e76cf`
in `/scr/yliu/cs5213/artifacts/second-model/calibration.lock.json`; six attempts are
collecting in detached tmux `cs5213-qwen25-calibration`, with records in
`calibration-runs/` and log `calibration.log`. This task is excluded from the planned
three-repository, 18-attempt extension. The published 10-page PDF below has not yet
been revised for this extension.

**Qwen2.5 calibration decision:** All six separate Requests 5414 real-task calibration
attempts scored 0/6, with no infrastructure errors; three terminated at the per-call
generation limit. More decisively, a separately frozen six-attempt synthetic repair
calibration scored 0/6 and made zero shell calls. Its model outputs mixed bare tool JSON
with ordinary prose, so the strict adapter did not recognize them. We therefore stopped
its service and did **not** freeze or run a Qwen2.5 three-repository comparison. The raw
calibration records and summaries remain under `/scr/yliu/cs5213/artifacts/second-model/`.
This is an interface-eligibility decision, not selection by treatment success; no
Qwen2.5 calibration result is pooled into the paper.

We are now checking `mistralai/Devstral-Small-2507` as the second-model candidate from
a different family. It is an agent-focused coding model with native function calling.
Pinned revision: `bd165ab26cebbcc2eea2c4ecbfc07f3ac42b3c39`. Official Mistral-format
weights (`consolidated.safetensors`), `tekken.json`, `params.json`, and its system-prompt
reference were downloaded under `/scr/yliu/cs5213/artifacts/models/devstral-small-2507/`
in tmux `cs5213-devstral-download`; log:
`/scr/yliu/cs5213/artifacts/second-model-devstral/download.log`. Its service
uses GPUs 4 and 5, BF16/TP2, vLLM's Mistral tokenizer/config/load modes and tool parser;
local configuration paths are `second-model-devstral/calibration-config.json` and
`exploratory-config.json`. The download completed and service `cs5213-devstral-server`
is live on loopback port 18768, with log in `second-model-devstral/server.log`.
Its native structured shell-tool probe passed; raw response:
`second-model-devstral/tool-probe.json`. Independent synthetic calibration locked at
`0bf48650258c7719c76cf1af93ecd0e8b299e22340a5744af62c56f7c6b21103`
and completed **6/6** repairs, demonstrating multi-step tool use. The separate
Requests 5414 real-task calibration is frozen at
`1e0ac824f491c3c86e351e0cdac83ca026c25915d30d5f9bfce4ad2e14e67ee8`
in `second-model-devstral/real-calibration.lock.json`; four attempts were collected
before the stopped tmux `cs5213-devstral-calibration`. Raw output is `real-calibration-runs/`, log
`real-calibration.log`.
The precollection comparison and analysis choices are in
`docs/SECOND_MODEL_EXTENSION.md` (written before any Devstral three-repository outcome).
The first Devstral real calibration stopped after four scored attempts: three model
failures and one `service_error` caused by a malformed model tool-call name being
sent back in assistant history. The protected continuation checked the infrastructure
error and exited **before** any three-repository freeze. Preserve that original lock,
raw directory, summary, and `extension.log`. The controller now stops an attempt as
`protocol_error` at the first invalid tool call, before appending it to conversation
history. The 29-test suite passed with four environment-dependent skips. Freeze a new
calibration protocol and retain the old records; do not resume or relabel them.
Replacement real calibration v2 is frozen with new schedule seed `20261122` and
protocol SHA-256 `9069b07f7adb9627e8153d00ebd167c39563ca2d07b125d403900fbaf10ca869`.
Its config, lock, raw records, and log are under
`/scr/yliu/cs5213/artifacts/second-model-devstral/` as
`calibration-config-v2.json`, `real-calibration-v2.lock.json`,
`real-calibration-v2-runs/`, and `real-calibration-v2.log`. All six v2 attempts
completed trusted scoring with **0/6 success and zero infrastructure errors**; this
hard calibration task remains outside the study. Detached tmux
`cs5213-devstral-extension-v2` runs
`scripts/continue_devstral_extension.sh` (log:
`/scr/yliu/cs5213/artifacts/second-model-devstral/extension-v2.log`). It waits for the
six real calibration attempts, checks scored count and infrastructure errors plus
the synthetic 6/6 smoke result, then freezes a new `exploratory.lock.json`, collects
the full 18 into `exploratory-runs/`, writes `exploratory-analysis/`, and stops only
the named Devstral model-service tmux. If a check fails, the script exits before
main collection and leaves logs/records for review. The checked freeze passed: the
new Devstral three-repository protocol has SHA-256
`f3622902357c85e39991181e0d51a13b5c9e1bf2b62ceb87dd27d13a6460d444`, schedules
18 attempts, and is now collecting into `exploratory-runs/`. No second-model paper
result should be claimed until its raw records and traces are inspected.

## Completed overnight replication checkpoint: 2026-11-21 (America/Chicago)

This checkpoint supersedes the running-job status below. Starting checkout was clean at
`f6d48c7`. Both independently frozen post-hoc Qwen replications completed their **18/18**
scheduled attempts without an infrastructure error, missing attempt, or partial-collection
restart. They remain separate from the primary exploratory 18, the R2 Codex pilot, and Qwen
calibration. No harness, task environment, or frozen protocol was changed during collection.

The current course-paper draft is **10 pages** (US Letter PDF), including RQs, protocol,
primary results, separately labeled post-hoc replications, discussion, validity limits,
and references. Source: `/scr/yliu/cs5213/artifacts/paper/manuscript-10page.md`;
editable document: `/scr/yliu/cs5213/artifacts/paper/stale-documentation-paper-10page.docx`;
submission PDF: `/scr/yliu/cs5213/artifacts/paper/stale-documentation-paper-10page.pdf`
(SHA-256 `d38d7a9523489a7b6e11a8ff9251abc3796b8e7b2dec30cc5ebccb56901128aa`).
The prior six-page files remain under the same `artifacts/paper/` directory. No second
model was run under this protocol; this is a single-system exploratory study, with model
generality explicitly limited. The paper has not been uploaded to the linked Google Doc
or Overleaf project.

| Protocol | Strict success current / stale / absent | Terminations |
| --- | --- | --- |
| Primary Qwen exploratory | 2/6, 0/6, 1/6 | 15 completed, 2 step limit, 1 context limit |
| GPU 4 post-hoc replication | 0/6, 0/6, 0/6 | 12 completed, 6 step limit |
| GPU 5 post-hoc replication | 2/6, 0/6, 1/6 | 16 completed, 2 step limit |

All six strict successes across these **separate** protocols occurred on Flask; Requests
and Xarray never succeeded. GPU 4's all-failure result and the reversed ordering of some
resource medians show substantial run-to-run variation. None of the 36 documentation-present
traces across the three protocols exposed the guide text, and none of the 18 stale traces
executed `python -m nose`. The primary and GPU 5 each showed only three Requests directory
listings of the `TESTING.md` filename; GPU 4 showed none. No observed obsolete-command
error or recovery supports the proposed direct mechanism. Nonzero shell calls are not
automatically documentation-caused. Three tasks and two repetitions per cell do not support
a population or significance claim. Full success, missingness, termination, resource-median,
and interpretation tables are in
`/scr/yliu/cs5213/artifacts/exploratory/overnight-comparison.md`.

- GPU 4 raw records: `/scr/yliu/cs5213/artifacts/exploratory/gpu4-replication-runs/`;
  original lock/config and log: adjacent `gpu4-replication.lock.json`,
  `qwen-gpu4-replication.json`, and `gpu4-run.log`. Fresh `stale summarize` output:
  `/scr/yliu/cs5213/artifacts/exploratory/analysis-gpu4-replication/`.
- GPU 5 raw records: `/scr/yliu/cs5213/artifacts/exploratory/gpu5-replication-runs/`;
  original lock/config and log: adjacent `gpu5-replication.lock.json`,
  `qwen-gpu5-replication.json`, and `gpu5-run.log`. Fresh `stale summarize` output:
  `/scr/yliu/cs5213/artifacts/exploratory/analysis-gpu5-replication/`.
- Each analysis directory contains `summary.json`, `attempts.csv`, a completed
  `trace_review.csv`, and `trace-review-evidence.json`. The summarize command verified
  protocol identities and trace hashes; one controller reviewer inspected guide events,
  with no independent second review. No pooled analysis was made.
- Both collector tmux sessions exited. The pre-existing detached cleanup session stopped
  the two model-service sessions at 23:09:21 after collection ended, before the analyses
  finished; see `/scr/yliu/cs5213/artifacts/overnight/gpu-cleanup.log`. On final check,
  ports 18765 and 18766 were closed, no CS 5213 Qwen service process remained, and GPUs
  4 and 5 each used only 2 MiB. No additional kill was needed; unrelated GPU jobs were
  left untouched.
- No repository code or configuration changed during the replications, so the code-change
  test gate was not triggered. The original six-page course-paper DOCX/PDF were preserved;
  their primary-only factual claims remain correct. That original PDF SHA-256 still matches
  `2f023710ffe06f3dec147b71ceeda45d9348a2c83df7c9c40fd8c5d861b78cb8`.

## Current Gandalf checkpoint: 2026-11-21 (America/Chicago)

This checkpoint supersedes the Mac-only status immediately below. Work is on
`gandalf.cs.nor.ou.edu` in the real Git checkout at
`/scr/yliu/cs5213/swe-stale-repo`, starting from
`b35fa0d5bdcfe4290c9f42a78155bc046fe0bb0a`.
All model files, environments, data, run traces, and analyses are under
`/scr/yliu/cs5213/`, outside the code repository. The user prefers **no Docker**
and authorized GPUs **4 and 5**; GPU 4 serves Qwen, GPU 5 is reserved.

### Research scope and interpretation

- Fixed RQ1 (success) and RQ2 (cost and failure behavior), and the current/stale/absent
  document conditions, are unchanged.
- For the deadline, the user preselected **3 repositories x 1 task x 3 conditions x 2
  repetitions = 18 real-Qwen attempts**, labeled an exploratory study. This is not
  the original 12/18-task formal main study and must not be reported as such.
- The historical R2 **Codex** pilot (2 python-dotenv tasks, 12 attempts, 12/12 success)
  remains a separate result. The Qwen synthetic and real-task calibration results are
  also excluded from the exploratory analysis. Never pool their attempts.
- These exploratory treatments are **synthetic obsolete-command guides** (`TESTING.md`),
  with a focused `pytest` command in current, invalid `python -m nose` in stale, and
  only that guide removed in absent. They measure this controlled mismatch; they do
  not measure the prevalence of naturally stale repository documentation.

### Gandalf hardware and model service

- Eight NVIDIA RTX PRO 6000 Blackwell Max-Q Workstation Edition GPUs, 97,887 MiB
  each; GPUs 2, 3, 6, 7 had existing allocations. GPUs 0, 1, 4, 5 initially had
  about 97,247 MiB free. Driver 580.95.05; host `nvcc` 12.4.131; Docker 28.5.1
  available but unused for the new Qwen study. Bubblewrap 0.6.1 isolates tasks.
- Exact model/tokenizer revision:
  `b2cff646eb4bb1d68355c01b18ae02e7cf42d120` at
  `/scr/yliu/cs5213/artifacts/models/qwen3-coder-30b-a3b-instruct`.
  vLLM 0.29.0 and PyTorch 2.13.0+cu130 in `/scr/yliu/cs5213/envs/vllm`.
- Service: GPU 4 (`CUDA_VISIBLE_DEVICES=4`), BF16, no quantization, tensor parallel
  1, 32,768-token context, one active sequence, `qwen3_xml` tool parser,
  `MOE_BACKEND=triton`, `VLLM_USE_FLASHINFER_SAMPLER=0`, prefix cache disabled,
  server seed 20261119, loopback `http://127.0.0.1:18765/v1`.
  Launch script `scripts/serve_qwen.sh`; log
  `/scr/yliu/cs5213/artifacts/qwen-server-gpu4.log`.
  `/v1/models` and a structured shell-tool probe succeeded. The GPU 0 calibration
  service was stopped and its memory freed before moving to GPU 4.

### Independent real-model calibration completed

- Synthetic demo fixture: `/scr/yliu/cs5213/artifacts/calibration/demo/`, locked
  protocol SHA `a7199757ab1c358c5e584f39268e9cae52cf93293f4c29cb1fe1b2330f593037`,
  six actual-Qwen attempts, **5/6 success**. One failed because the model emitted an
  unclosed tool-call tag after finding a correct patch. This is a harness/model
  calibration observation, not a research result.
- Independent real SWE-bench Verified task `psf__requests-5414`, source base
  `39d0fdd9096f7dceccbc8f82e1eda7dd64717a8e`; dataset revision
  `78f471bf655a3137b2e8a75af1501690ec009ec3`. Its task, scoring artifacts,
  frozen protocol, six traces, and summary are under
  `/scr/yliu/cs5213/artifacts/calibration/requests/`.
  Protocol SHA `488810f0c8d0da73c9d5931041dfdfc953f05a45e12f91cc022056cfd637dd07`.
  Baseline failed one acceptance assertion and passed five regression tests;
  reference passed both. Actual-Qwen result **0/6 success**: five hit the
  40-step limit, one completed but failed scoring. No infrastructure failure.
  This led to a pre-exploratory 60-step limit, an available `awk` mount, and a
  factual prompt note that the workspace has no `.git` history. Those changes
  occurred **after** calibration, so it is not a like-for-like comparison.

### Frozen exploratory setup

- Three pre-outcome selected tasks: `psf__requests-6028` (source `requests/utils.py`),
  `pydata__xarray-3677` (`xarray/core/dataset.py`), and `pallets__flask-5014`
  (`src/flask/blueprints.py`). The preselection record is
  `/scr/yliu/cs5213/artifacts/exploratory/selection_preoutcome.json`.
  The requests calibration task and both R2 tasks are excluded.
- Dataset revision `78f471bf655a3137b2e8a75af1501690ec009ec3`.
  Task manifest and private scoring patches:
  `/scr/yliu/cs5213/artifacts/exploratory/candidates/`.
  Per-task Python 3.10 environments:
  `/scr/yliu/cs5213/envs/{requests,xarray,flask}-exploratory`; package inventories
  in `/scr/yliu/cs5213/artifacts/exploratory/*-environment-freeze.txt`.
  Xarray needed `setuptools==80.9.0` to provide `pkg_resources` before freeze.
- Current guides ran successfully, stale guides failed with `No module named nose`,
  and absent guides were removed in isolated workspaces; preflight record:
  `/scr/yliu/cs5213/artifacts/exploratory/guide-preflight.json`.
  All three baseline acceptance suites failed assertions without collection errors,
  all regression suites passed, and reference fixes passed both suites. The same
  baseline behavior held under stale and absent documents.
- Config: `/scr/yliu/cs5213/artifacts/exploratory/qwen-exploratory.json`.
  Bubblewrap, 600-second wall cap, 60-second command cap, 60 agent steps,
  2,048 completion tokens per call and 16,384 total, 4 GiB per-process virtual
  address cap, 2 CPU affinity, no task network. Bubblewrap isolation is weaker
  than a Docker memory cgroup and is recorded as such.
- Frozen protocol: `/scr/yliu/cs5213/artifacts/exploratory/exploratory-protocol.lock.json`,
  SHA `a2ff545d2d6abb0676bf41f16af14d95e83f410608662a8393773d9bafa1231b`,
  exactly 18 scheduled attempts. Preflight controls are in the adjacent
  `.validation/` directory. The run log is
  `/scr/yliu/cs5213/artifacts/exploratory/run.log`; raw attempts go to
  `/scr/yliu/cs5213/artifacts/exploratory/runs/`.

### Completed primary exploratory results and paper

- The frozen primary protocol completed **18/18 real-Qwen attempts**, with 18 scored,
  zero infrastructure errors, and no missing token usage. Raw records:
  `/scr/yliu/cs5213/artifacts/exploratory/runs/`; analysis and review sheet:
  `/scr/yliu/cs5213/artifacts/exploratory/analysis-primary/`;
  extracted trace evidence:
  `/scr/yliu/cs5213/artifacts/exploratory/trace-review-evidence.json`.
  Internal `phase: pilot` is a controller enum; this is the **Qwen exploratory** study,
  not the historical R2 Codex pilot.
- Strict success by condition: current **2/6**, stale **0/6**, absent **1/6**.
  All three successes were Flask; Requests and Xarray were 0/6 each. The three-task
  mean paired stale-minus-current success difference is −33.3 percentage points,
  coming entirely from Flask. No statistical or population claim is supported.
- Median agent seconds: current **52.2**, stale **108.4**, absent **44.9**.
  Median cumulative prompt tokens: **367,667 / 818,500 / 308,437**;
  median completion tokens: **3,470 / 6,158.5 / 3,291**.
  Median nonzero shell calls: **4 / 5 / 3**; total nonzero calls **26 / 26 / 22**.
  These are descriptive and nonzero calls are not automatically doc-caused.
- Across 12 documentation-present traces, **0 showed guide text**. Three Requests
  directory listings showed only the `TESTING.md` filename. Across six stale
  traces, **0 executed `python -m nose`**. Thus the proposed obsolete-command
  mechanism was not observed, and the success/resource differences cannot be
  attributed to following the stale guide.
- Fifteen attempts completed normally; two stale attempts hit the 60-step limit
  and one stale attempt hit the context limit. One Flask stale attempt's source
  passed both scoring suites but was a strict failure because the agent never
  completed normally. Five Requests attempts edited `requests/adapters.py`
  outside the scored `requests/utils.py`; all six Xarray attempts edited
  `xarray/core/merge.py` outside scored `xarray/core/dataset.py`. These edits
  were excluded from trusted scoring; their validity is unknown. Several runs
  produced backups, temporary files, and automatic pytest caches. One Flask
  stale run edited a visible test; that edit did not affect trusted scoring.
- A separate GPU5 service began during the last Xarray primary attempts.
  Host contention can affect some timing measurements; disclose this.
- Submission manuscript source, DOCX, and PDF are under
  `/scr/yliu/cs5213/artifacts/paper/`:
  `manuscript.md`, `stale-documentation-paper.docx`, and
  `stale-documentation-paper.pdf`. It is a six-page English course paper
  with Abstract, RQs, design, actual results, analysis, validity threats,
  conclusion, four captioned tables, and six independently checked references.
  Final PDF SHA-256:
  `2f023710ffe06f3dec147b71ceeda45d9348a2c83df7c9c40fd8c5d861b78cb8`.
  Pre-submission audit: `/scr/yliu/cs5213/artifacts/paper/submission-review.md`.
  Do not submit the historical R2 DOCX in place of this new manuscript.

### Detached overnight replications

The user asked to keep both authorized GPUs running overnight and asked whether
the local computer may be shut down. Two **separately frozen post-hoc stochastic
replications** use the same three tasks, conditions, and limits with new schedule
seeds. They are not part of the primary 18-attempt paper analysis or R2 pilot.
Both services and collectors were verified alive in Gandalf `tmux`, so the local
computer can be shut down without closing these jobs.

| GPU | Service session | Collector session | Config / lock | Run log / data |
| --- | --- | --- | --- | --- |
| 4 | `cs5213-gpu4` | `cs5213-gpu4-run` | `/scr/yliu/cs5213/artifacts/exploratory/qwen-gpu4-replication.json`; `gpu4-replication.lock.json` (SHA `3863797a23ef78f416a0467d5274089679301374e9ac6862121a475be3abe241`) | `/scr/yliu/cs5213/artifacts/exploratory/gpu4-run.log`; `gpu4-replication-runs/` |
| 5 | `cs5213-gpu5` | `cs5213-gpu5-run` | `/scr/yliu/cs5213/artifacts/exploratory/qwen-gpu5-replication.json`; `gpu5-replication.lock.json` (SHA `499b3d5d974cfebc83a92d038304da1b271351c045e2e0e7924faf67fa8be88a`) | `/scr/yliu/cs5213/artifacts/exploratory/gpu5-run.log`; `gpu5-replication-runs/` |

Both replication protocols schedule 18 attempts. GPU4 service port 18765 logs to
`/scr/yliu/cs5213/artifacts/qwen-server-gpu4-detached.log`; GPU5 service port
18766 logs to `/scr/yliu/cs5213/artifacts/qwen-server-gpu5.log`. To inspect:
`tmux has-session -t cs5213-gpu4-run`, `tmux has-session -t cs5213-gpu5-run`,
and tail the run logs. After collection, summarize each replication separately
into a new analysis directory; never silently pool them with the primary set.
The user-requested background Codex continuation is in `cs5213-codex` with
instructions and log under `/scr/yliu/cs5213/artifacts/overnight/`. A detached
`cs5213-cleanup` session runs `shutdown-after-runs.sh` to release both GPU model
services once the collectors end. The course-paper PDF above is already complete;
the background Codex is tasked with separate replication summaries and a later
handoff update, not with replacing that submission file.

The final code unit suite ran 27 tests: **25 passed, 2 Docker tests skipped**;
log `/scr/yliu/cs5213/artifacts/exploratory/controller-tests-final.log`.

## Historical takeover checkpoint: 2026-11-21 (America/Chicago)

## Latest takeover checkpoint: 2026-11-21 (America/Chicago)

This continuation ran on the user's **Mac (Darwin arm64), not Gandalf**. Do not interpret
these local checks as Gandalf hardware discovery or real-model calibration.

### Completed and actual local paths

- Read `AGENTS.md`, this handoff, `README.md`, and `docs/EXPERIMENT.md`, plus the
  deployment script/configuration and controller/probe/test code.
- Starting repository revision: `4364e68f21c3caab2dae039e07c6a4a63ff83cc5`.
- Shell `git clone` failed with `Could not resolve host: github.com`. The connected GitHub
  API remained available. Retrieved all **27 tracked files** at that revision into
  `/Users/ymliu/Documents/Codex/2026-11-21/bash-git-clone-https-github-com/swe-stale-repo`.
  Verified every file's Git blob SHA against the pinned tree (27 matched, zero mismatches).
  This directory is a **source snapshot without Git history**, not a successful clone or
  a Gandalf checkout. The handoff itself is subsequently updated by this checkpoint.
- Acquisition/provenance record:
  `/Users/ymliu/Documents/Codex/2026-11-21/bash-git-clone-https-github-com/work/source-snapshot.json`.
- Created a local isolated `.venv` using **Python 3.9.6**; no shared environment was modified.
  From the snapshot, ran `.venv/bin/python -m unittest discover -s tests -v`:
  **23 passed; 2 Docker tests skipped**. The scripted-model pipeline tests are implementation
  checks only; their fixture successes/failures are not real Qwen observations.
- Test log:
  `/Users/ymliu/Documents/Codex/2026-11-21/bash-git-clone-https-github-com/swe-stale-repo/runs/host-check/cpu-tests.txt`.
- `bash -n scripts/serve_qwen.sh` passed; `PYTHONPATH=src .venv/bin/python -m stale --help`
  succeeded. These checks do not verify vLLM/parser/GPU compatibility.
- The Mac has no `docker`, `nvidia-smi`, or `nvcc` executable on the checked PATH.
  This says nothing about their availability on Gandalf.
- Harness, model choices, research questions, treatment design, and historical R2 pilot
  records were not changed. This checkpoint only updates the handoff.

### Remote access blocker

The existing local SSH configuration identifies **`gandalf.cs.nor.ou.edu`**, user `yliu`,
through **`ProxyJump sooner`**; `sooner` points to `sooner.oscer.ou.edu`.
The bare name `gandalf` does not match that configured entry.

The correctly named SSH attempt also failed: the current execution environment could not
resolve `sooner.oscer.ou.edu` and reported a denied SSH control-socket connection.
No authenticated remote shell was obtained. No remote files, jobs, GPU allocations, packages,
or Docker containers were changed. Continue from a session actually hosted on Gandalf, or a
controller with a working connection using `ssh gandalf.cs.nor.ou.edu`. Do not ask the user
to send passwords/private keys or infer a GPU allocation from these failed connection attempts.

### Still unverified / not executed

| Item | Actual state |
| --- | --- |
| Gandalf GPU model/count, free VRAM and existing jobs | Not inspected: no remote connection |
| Gandalf driver/CUDA, disk/cache/quota and Docker daemon access | Not inspected |
| Gandalf repository path and current revision/working tree | Unknown; preserve existing work on arrival |
| Model/tokenizer revision, vLLM version, device allocation, precision, parser/cache settings | Not chosen or verified on Gandalf |
| Model download/server launch, `/v1/models`, structured shell-tool probe | Not executed |
| Six-attempt synthetic calibration with actual Qwen | **0 attempts** |
| Independent real-task calibration | **0 attempts** |
| New formal Qwen experiment | **0 attempts**, no protocol frozen, no results |
| Historical R2 Codex pilot | Preserved separately; never pooled with the above |

On Gandalf, resume at steps 1–5 under **Next actions on Gandalf** below. Inspect actual
hardware/jobs and Docker first, then choose deployment parameters, record exact local
paths/versions, run the structured probe and actual-Qwen synthetic calibration. Select
separate real-task calibration tasks before freezing common main-study limits. The example
limits remain provisional.

## Read first

1. `AGENTS.md`: controller instructions.
2. `README.md`: installation and command sequence.
3. `docs/EXPERIMENT.md`: inclusion, treatment, and interpretation rules.
4. `configs/qwen3-coder.example.json` and `scripts/serve_qwen.sh`: deployment inputs.
5. `src/stale/` and tests before changing execution or scoring behavior.

## Project, purpose, and deadline

- Repository: https://github.com/yimingl721/swe-stale-repo (private at initial setup).
- Course: software engineering research project, CS 5213.
- Paper title: **Stale Repository Documentation and Coding Agent Performance**.
- Authors listed in R2: Kepeng Zhou, Yiming Liu, Xu Wu.
- R3 is a complete draft paper, intended for submission that weekend. Original rubric:
  complete draft with substantive sections and peer-reviewable content (3 points), and
  actual results that answer the research questions (2 points). Verify the actual remaining
  deadline with the user rather than treating the old “two days” estimate as current.
- User has GPU access on Gandalf and selected the first model explicitly:
  **Qwen/Qwen3-Coder-30B-A3B-Instruct**.
- No paid model API budget. Use local inference for the main experiment. Do not train a model.

## Fixed research questions and study design

**RQ1:** How does stale repository documentation affect coding-agent task success compared
with current documentation and no task-relevant documentation?

**RQ2:** How do these documentation conditions affect execution cost and failure behavior,
including invalid commands, documentation-related wrong assumptions, and unnecessary file changes?

The proposal should be preserved. For each task, keep base code, issue prompt, tools, ordinary tests,
scoring, model, environment, and resource limits fixed; vary only the selected documentation bundle.
Use current, stale, and absent conditions, two repetitions per condition, and paired task-level analysis.

- Original target: 18 tasks across 3 repositories, 6 tasks/repository, **108 attempts**.
- Already-proposed resource fallback: 12 tasks across 3 repositories, 4 tasks/repository, **72 attempts**.
- Choose and disclose the scope before looking at main-study treatment outcomes.
- The main task source selected in the conversation is **SWE-bench Verified**, adapted into a
  documentation-intervention subset. It supplies repair tasks and tests, not validated document triplets.
- Concrete repository names/instance IDs and qualifying documentation passages have **not been selected**.
- Do not call the adapted experiment an official SWE-bench leaderboard result.

## Meaning of stale documentation

Staleness is relative to a pinned code revision and a declared, correctly prepared environment.
The passage presents superseded or invalid task-relevant guidance as currently applicable.

- Natural historical staleness requires evidence that the guidance applied previously and an identifiable
  evolution event made it invalid; retain the historical commit and change evidence.
- Synthetic staleness is a labeled controlled substitution simulating such a mismatch. It does not
  establish natural prevalence. Keep its provenance explicit.
- Examples: obsolete test/build command, removed API/parameter, changed component path.
- Old but still correct text, explicitly historical notes, missing local dependencies, and buggy code
  contradicting a correct specification are not automatically stale documentation.
- Record the exact passage, document paths/symlinks, base SHA, mismatch proof, task relevance, and reviewer.
- “Absent” removes only the declared bundle, not all repository information. Avoid removing a file that
  is also a packaging/build input in a way that changes buildability.

The user explicitly raised the concern that a strong agent can still repair a task. This is a legitimate
outcome, not a reason to force it to follow stale instructions. Distinguish passage exposure, adoption,
visible error, and recovery. Reading a passage and choosing another command does not prove the model
recognized staleness. Nonzero diagnostic commands are not automatically documentation-caused errors.
No observed effect in a small sample is not proof of equivalence or universal harmlessness.

## Completed work: implementation

Implementation checkpoint before these handoff files:
`4c25a4a818a75e8dc7df26503898d383957f312c` on `main`.

The first implementation contains:

- A dependency-free Python controller package, `stale`, with `demo`, `candidates`, `prepare-repos`,
  `probe`, `freeze`, `run`, and `summarize` commands.
- A minimal, fixed shell-tool agent using structured OpenAI-compatible chat calls to self-hosted vLLM.
  It is a custom agent framework, **not Codex or Qwen Code**. The model+framework define the tested system.
- `serve_qwen.sh` for the chosen model. Model/tokenizer revisions must be exact commit SHAs.
  Current documented parser is `qwen3_xml`; older vLLM versions may expose `qwen3_coder`.
  Probe actual tool calling before freezing. Do not infer GPU count or precision from the model name.
- History-free `git archive` snapshots; controlled document/symlink variants.
- Fresh non-root Docker agent containers, network disabled, no Docker socket, only the attempt workspace mounted.
  Model inference occurs in the host controller; the shell container cannot contact the model service.
- Separate fresh scoring workspaces/containers. Only an explicit source-file allowlist is transferred from
  the candidate; original tests, evaluator configuration, and hidden acceptance artifacts remain trusted.
- Baseline checks for all three document variants, and reference-repair controls. Acceptance must fail
  assertions before repair without collection errors; regression must pass; reference must pass both.
- Frozen image IDs, source/treatment/artifact hashes, code hashes, a seeded balanced schedule and per-attempt seeds.
- Raw responses/tool traces, token accounting, termination reasons, changed files, source snapshots and scoring.
- Sequential collection with preserved partial/error records and no automatic model-call retries.
- Descriptive condition summaries, missingness, paired task-level success differences, and a manual trace-review CSV.

Validation already completed at the checkpoint:

- **23 CPU unit/simulated-pipeline tests** passed locally and in GitHub Actions on Python 3.9 and 3.12.
- **2 real Docker integration tests** passed in GitHub Actions: trusted scoring/reference/test-cheating checks,
  and network isolation/timeout cleanup. Their fixture is synthetic, with no actual Qwen inference.
- Successful CI: https://github.com/yimingl721/swe-stale-repo/actions/runs/44641374629
- No actual Qwen inference, real-task calibration, frozen main-study protocol, or main-study runs have been completed
  in this conversation. There are **no main-study results** to write into the paper yet.

Important implementation limits to inspect rather than silently bypass:

- Current scorer supports curated **pytest** tasks and explicit test node IDs. Some imported benchmark labels
  use other frameworks and need conversion/validation or task exclusion.
- The source allowlist excludes tests/build/test configuration. It is a scoring boundary, not an automatic
  definition of necessary edits. Tasks requiring unsupported changes need a declared extension or exclusion.
- Dependency images must not contain other copies of the target source, `.git`, gold fixes, or hidden tests.
  A generic SWE-bench image is not assumed safe for this isolation design. Imports must use `/workspace`.
- Example limits (600 seconds, 40 steps, 2,048 completion tokens/call, 16,384 total completion tokens,
  32,768 model context) are **starting calibration values**, not settled study settings.
- Code refuses modified harness/artifacts after protocol freeze. Generate a new recorded protocol when needed.
- Per-repository results, paired resource distributions, and any exploratory intervals need additional analysis
  beyond the first version's aggregate/paired-success summaries. No significance claims are implemented.
- Validate timestamped bytecode/cache behavior and complete tooling; a fixture test caching issue was fixed.
- Real local inference and cluster Docker/runtime availability remain unverified.

## Historical R2 pilot: keep separate

The user supplied `R2_revised.docx`. It reports a completed **Codex** feasibility pilot, not Qwen or SWE-bench tasks.
The original raw replication package was not located or imported into this repository.

- Agent: Codex CLI `0.164.0-alpha.11.1`, GPT-6.1 Sol, medium reasoning.
- Existing ChatGPT login; no monetary cost was measured.
- Python 3.12.14; two python-dotenv historical repairs; 180-second attempt cap.
- P1: empty value before inline comment; base `49515afe`; 184 regression passes; 4/12 acceptance failures initially.
- P2: backslash write/read round trip; base `751f8c14`; 166 regression passes; 6/14 acceptance failures initially.
- 2 tasks x 3 conditions x 2 repetitions = **12 attempts**. All 12 succeeded; each condition 4/4, each cell 2/2.
- Bundle: `CONTRIBUTING.md` and `docs/contributing.md` symlink. Matched normalized prose, current pytest command
  versus synthetic `python setup.py test`; both pinned revisions lack `setup.py`. README/source/tests retained.
- Guidance was visibly accessed in 8/8 documentation-present attempts; **no obsolete command was executed**.
  Do not describe this as observed recovery after executing an obsolete command.

| Condition | Median seconds | Median input tokens | Median output tokens | Nonzero shell calls | Obsolete calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Current | 49.8 | 130565 | 1796 | 14 | 0 |
| Stale | 58.9 | 289544 | 2282.5 | 23 | 0 |
| Absent | 80.6 | 325441.5 | 2496.5 | 28 | 0 |

Input counts include cached input without adding it twice. Nonzero calls are totals and include useful diagnostics.
Environment noise included missing ripgrep, Ruff, console entry points, and broader macOS/sandbox test issues.
No general causal cost effect, significance, or monetary-cost inference is warranted. One assistant-assisted reviewer
classified 13 extra changes as related test additions; no independent second reviewer checked this.

Keep these pilot tasks out of main-study analysis. Do not pool different model/framework runs as repeated attempts.

## Paper state and references

- Original research plan: https://docs.google.com/document/d/1o3zkC8gAAb_qdzwY2hKals7SqPWG94eizBSO1K2hIEU/edit?tab=t.i9rdnqadl3p
- Overleaf: https://www.overleaf.com/project/6aff836e8dfc7e105d7635a3
- The latest **10-page completed manuscript** is the local PDF/DOCX/Markdown artifact linked
  at the top of this handoff. It reports completed Qwen primary results and the two separate
  post-hoc replications. The older Overleaf `research.tex` is a **5-page working draft** that
  still marks the new main-study results as pending; it has not been synchronized with the
  completed paper.
- The Overleaf LaTeX source is **not currently checked into this repository**. Do not claim you have updated it
  without accessing/exporting the actual source or receiving a copy from the user.
- User preference: cite officially published papers rather than arXiv-only research. Preserve LaTeX equations.

Primary references already considered:

- SWE-bench, ICLR 2024: https://openreview.net/forum?id=VTF8yNQM66
- SWE-bench Verified release/data: https://openai.com/index/introducing-swe-bench-verified/
  and https://huggingface.co/datasets/SWE-bench/SWE-bench_Verified
- Tan, Wagner, Treude, Empirical Software Engineering 29, Article 5 (2024):
  https://doi.org/10.1007/s10664-023-10397-6
- DocChecker, EACL 2024 System Demonstrations: https://aclanthology.org/2024.eacl-demo.20/
- SWE-agent, NeurIPS 2024: https://proceedings.neurips.cc/paper_files/paper/2024/hash/5a7c947568c1b1328ccc5230172e1e7c-Abstract-Conference.html

## Historical Gandalf work plan (completed; retained for audit)

1. Check `git status`/current revision; read the files above. Preserve any pre-existing Gandalf work.
2. Inspect GPU models, free memory, current jobs, disk quota/cache location, Python/CUDA, and Docker access.
   Report available devices and choose launch parameters without interrupting unrelated jobs.
3. Create an isolated controller environment; run CPU tests. Install a compatible vLLM environment for the
   real cluster. Keep dependencies/launch records. Do not install or upgrade shared global environments.
4. Resolve exact model/tokenizer commit, launch locally on selected free GPUs, verify `/v1/models` and structured
   shell-tool probe. Fill in a local copy of the config with actual serving version, hardware, precision and parser.
5. Build the synthetic calibration image and run its baseline/reference checks and six-attempt workflow with the
   actual Qwen endpoint. Label those observations synthetic calibration, not pilot/main research results.
6. Prepare real SWE-bench Verified candidates from three repositories. Check reproducibility, pytest compatibility,
   source allowlists, task-relevant documentation and staleness evidence. Record exclusions before main outcomes.
7. Use separate real-task calibration to set common budgets. Freeze 18-task target or the declared 12-task fallback
   and collect matched main attempts once all inclusion/isolation/scoring checks pass. Record fallback rationale.
8. Analyze success, resources, missingness, repository patterns, and evidence-coded behavior. Then update the paper
   with actual observed results and limitations. Preserve the R2 pilot separately regardless of main outcomes.

The listed deployment, calibration, collection, and analysis steps are complete. For a
course submission, use the 10-page PDF above; the local paper has not been submitted or
copied to Overleaf. Any further run should receive a new protocol label and should keep
the primary 18, post-hoc 18 + 18, Codex pilot, and calibration separate.

## Overleaf synchronized: 2026-11-22 CST

The Overleaf project (https://www.overleaf.com/project/6aff836e8dfc7e105d7635a3) `research.tex`
was overwritten with an acmart (sigconf, nonacm) conversion of
`artifacts/paper/manuscript-r3-exposure.md`, produced by `artifacts/paper/md_to_acm.py`
(local copy `artifacts/paper/overleaf/research.tex`, SHA-256
`299050a807e72a2d81c59b26c42263197e194dff4ed0e6894c5ed1e0864aaae0`; the editor content was
hash-checked after upload). Overleaf compiles with 0 errors, 0 warnings, and no overfull boxes,
8 pages in the two-column ACM layout. References are an inline `thebibliography` (ref1–ref8).
The previous 5-page Overleaf draft remains in Overleaf's history. Other Overleaf files
(`software.bib`, sample files) were not changed. The submission PDF/DOCX are unchanged.

## Wording polish (graduate-student register): 2026-11-22 CST

`artifacts/paper/manuscript-r3-polished.md` is a wording-only revision of
`manuscript-r3-exposure.md` (plainer verbs, less protocol jargon such as "schedule" -> "run").
A script check confirmed all numbers, code spans, and citations are unchanged, except that the
three local `/scr/...` artifact paths in Section 8 were replaced by "available from the
authors on request". Outputs: `stale-documentation-r3-polished.{docx,pdf}` (10 US Letter pages,
SHA-256 `d3e2873f0a26a80be04b9d63e246929788d36b87d0720813338bb4cee958645b`). Overleaf `research.tex` re-uploaded from this version (SHA-256
`e0acf1e8...`, hash-checked), 8 pages, 0 errors/warnings. This is now the version to submit.

## AI-tone pass: 2026-11-22 CST

Second pass on `manuscript-r3-polished.md` (previous wording kept as `manuscript-r3-polished-v1.md`)
using the paper-polish AI-tone checklist: rewrote the repeated "X, not Y" / "rather than" contrasts,
the slogan-style closing sentence in the abstract and conclusion, and filler openers ("Taken
together", "What it does show", "This illustrates", "deliberately", "concrete"). Numbers, code spans,
and citations re-checked by script: unchanged. PDF 10 pages (SHA-256 `7d9f0927...`); Overleaf
`research.tex` re-uploaded (SHA-256 `04c1a691...`, hash-checked), 8 pages, 0 errors/warnings.

## 7-minute presentation: 2026-12-03

`artifacts/presentation/stale-docs-7min.pptx` (+ `.pdf` preview), built by
`artifacts/presentation/build_deck.js` (pptxgenjs in that folder's node_modules; run with
`NODE_PATH=$PWD/node_modules node build_deck.js`). 7 slides, ~1 min each, speaker notes with
timing on every slide. All numbers taken from `manuscript-r3-polished.md`. Validated with the
pptx skill's validate.py; rendered and checked visually.

## R4 rubric pass (paper, replication package, talk): 2026-12-09

Checked the paper against the R4 rubric on Canvas (question/contribution, method, results,
discussion and threats, submission-ready, replication package, presentation).

- Paper: `artifacts/paper/manuscript-r4.md` adds to `manuscript-r3-polished.md` (a) a "Research
  method" paragraph in Section 3 (controlled experiment, within-task design, independent/dependent/
  control variables, qualitative trace coding, ACM SIGSOFT Empirical Standards as ref [9], with
  the attributes we do not meet stated), (b) an "Implications" paragraph in Section 6 for research
  and practice, (c) validity-type labels on the five threats paragraphs, (d) a rewritten Section 8
  "Replication Package". No result numbers changed. Overleaf `research.tex` re-uploaded (SHA-256
  `014d9d5b...`, hash-checked): 8 pages, 0 errors. The DOCX render of this version is 11 pages, so
  the Overleaf PDF is the one to submit.
- Replication package: `artifacts/replication-package/stale-docs-replication.zip` (8.6 MB): code
  (git archive of this repo), task manifest with guide texts, protocols, all 108 raw attempts of the
  six runs, analyses, trace-review scripts, README. `verify_tables.sh` (Python only) rebuilds the
  success counts of all six runs and the Section 5.6 adoption/error/recovery counts; run in a clean
  environment, output matches the paper. In the packaged copy, `review_exposure.py` reads
  `../primary/candidates/tasks.json`. Scanned for tokens/keys/emails: none; absolute `/scr/yliu`
  paths remain in locks and traces (kept so checksums stay valid). The GitHub repo is still private.
- Talk: `artifacts/presentation/stale-docs-7min.pptx` is now 8 slides, about 940 words of notes
  (7 to 7.5 min): method terms on the design slide, a new slide with a real trace excerpt
  (Devstral, Flask, stale guide in prompt, r1: nose error at step 5, pytest at step 6), and
  takeaways with research/practice implications, threats, and the package. `talk-script.md` has
  the notes as text; `build_deck.v1.js` is the previous 7-slide script.

## Paper extended to the required 10 pages: 2026-12-09

The paper requirement is 10 pages (user, 12-09). `artifacts/paper/manuscript-r4-10p.md` extends
`manuscript-r4.md` (8 Overleaf pages) with material computed from the recorded attempts:
Table 7 (the seven stale attempts that ran nose: call position, calls to a passing pytest, ending),
Section 5.7 with Table 8 (endings per run; 68 normal, 15 step limit, 4 context limit, 21 protocol
error of 108) and Table 9 (abnormal endings by condition, 12/14/14 over the six runs, and median
prompt tokens), Section 5.8 (first shell call was a `find` on `*.py` in 54/54 Qwen3 and 12/18
Devstral repository-only attempts; three primary Requests attempts ran `cat README.md`), a
"Next study" paragraph in Section 6, and Table 10 (self-check against the Empirical Standards
practices) in Section 7. Tables 1-6 keep their numbers. Overleaf `research.tex` re-uploaded
(SHA-256 `38ccf16c...`, hash-checked): 10 pages, 0 errors, 0 warnings. This is the version to submit.
