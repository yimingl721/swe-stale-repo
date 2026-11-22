# Gandalf Codex handoff

This is the durable research context from the ChatGPT conversation. It hands over the
project's decisions and state, not the original chat/session database or login credentials.
The next Codex runs on Gandalf and should inspect that machine rather than assume its hardware.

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
- The prior assistant created `research.tex` as the Overleaf main file, kept ACM sample files, and compiled a
  **5-page working draft**. It includes R2 pilot results, formal definitions, related work, planned main design,
  measures/equations, discussion, and validity threats. Main-study results are explicitly pending.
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

## Next actions on Gandalf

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

Update this file after concrete progress so another machine/session can continue without reconstructing the chat.
