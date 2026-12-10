# Instructions for the research controller

Read `HANDOFF.md`, `README.md`, `docs/CONTROLLER.md`, and `docs/EXPERIMENT.md` before continuing this project.
This file governs development of the experiment harness. Do not copy it, the handoff,
gold patches, scoring artifacts, or controller logs into an evaluated task workspace.

- Preserve the proposal's RQ1/RQ2 and the current/stale/absent documentation comparison.
- First evaluated model: `Qwen/Qwen3-Coder-30B-A3B-Instruct`, self-hosted. There is no paid model API budget.
- Discover Gandalf's actual hardware and existing jobs before choosing GPU devices or parallelism.
  Do not interrupt other jobs or assume that all visible GPUs are available.
- Distinguish implementation tests, synthetic calibration, the historical R2 Codex pilot, and the main experiment.
  Never describe simulated responses or CI test fixtures as research observations.
- Review task eligibility and documentation mismatch evidence independently of treatment outcomes.
  Do not select a weaker model or cherry-pick tasks just to make stale documentation harmful.
- Keep evaluated source/tests/environment matched across conditions and keep trusted scoring isolated.
- Freeze weights, agent configuration, task list, limits, and analysis choices before main collection.
  Preserve raw records and prior protocol locks. Changes after freezing require a separately recorded revision.
- Run `python -m unittest discover -s tests -v` after code changes. Real container tests additionally require
  `STALE_DOCKER_INTEGRATION=1` and the prebuilt `stale-demo:local` image; see README.
- Commit reproducible code/configuration templates and concise progress notes. Do not commit credentials,
  machine-specific secrets, model weights, or unsanitized raw runs.
- Update `HANDOFF.md` with actual paths, configurations, completed checks, and remaining work when handing back.
