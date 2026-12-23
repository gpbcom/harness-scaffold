# 🎫 T2.07: Generation of the skeleton and the harness with progress bars

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07), no fixed dates (sprints are ordering groups): the setup, end to end, and the interview's answers feeding it
- **Epic:** [E2.2 Setup wizard](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the wizard, the summary and `harness.yaml`, the generation with progress bars, the replay and the resume

## 🔭 What it delivers

- The generation, step by step, once the summary is confirmed, in the order [UC-F1-07 Generate the skeleton and the harness](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md#main-flow) lists: `git-init`, `skeleton:<pack>` for each language, `module:<name>`, `harness:<tool>:<scope>` for each AI coding tool, `ci:<host>` and `verify`.
- Each pack's skeleton, for the toolchain `harness.yaml` selects for it (the pack's default when the entry is a bare id), as [REQ-T02-05 Variants of a pack for other tools](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and [D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) state, through the interface of [I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations).
- Each adapter's harness files, written through the managed files of P1: templates rendered with the answers of `harness.yaml`, overrides merged, each file written to a temporary name then renamed, and listed with its hash in the manifest of its scope, as [REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md), [REQ-T07-02](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) and [REQ-T07-03](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md) state.
- A progress bar per step with its title and file count, and plain one-line events with no terminal or with `NO_COLOR`, as S-F1-04 Generation progress shows.
- The done screen with the next steps, as S-F1-05 Done and next steps shows.
- A step recorded `done` only after its files are written, `failed` with its cause on an error, and `skipped` with its reason for an adapter not built yet, as [UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md#error-flows) and [E-F1-02 Setup step](../../specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) state.
- The code in `src/hscaffold/modules/setup/` and `src/hscaffold/packs/`, its tests in `tests/setup/` and `tests/e2e/`, laid out as [Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout) says.

## 📚 Features, use cases and business rules

- [📝 UC-F1-07 Generate the skeleton and the harness](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)
- [🔀 FL-F1-01 Set up an empty project](../../specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md)
- [📏 BR-F1-01 Nothing is written before the summary is confirmed](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)
- [📏 BR-F1-05 Each step can run again and skips what is done](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)
- [📏 BR-F1-06 No credential is ever written to `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
- [📏 BR-F3-01 A managed file belongs to the tool](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [🗃️ E-F1-02 Setup step](../../specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md)
- [🗃️ E-F3-01 Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [🗃️ E-F3-02 Override](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)
- [📌 REQ-T02-05 Variants of a pack for other tools](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)
- [📌 REQ-T07-01 Templates rendered with the project's configuration](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
- [📌 REQ-T07-02 Manifest of managed files](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
- [📌 REQ-T07-03 Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📌 REQ-T07-05 Line endings and encodings right on every platform](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)
- [📌 REQ-T09-01 Rich prompts, summaries and progress bars](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)
- [📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📌 REQ-T09-07 Colours and icons in every output](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T01-04 Logs on stderr, a stable stdout for scripts](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)
- [📜 D10 `init` creates the harness and the project skeleton](../../specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `modules/setup/` holds the generation of `init`, `packs/` the skeletons, and `commands/` holds no logic.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations): the skeleton and the toolchain commands a pack declares by name, which the generation reads for the toolchain `harness.yaml` selects.

## 🖥️ Screens touched

- ➖ No screen: S-F1-04 and S-F1-05 are terminal screens whose page file names, s-f1-04-generation-progress.md and s-f1-05-done-and-next-steps.md, do not match the screen page pattern, so they cannot be linked.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): the generation of the shipped templates takes under 5 seconds on a laptop (NFR-PERF-02, Proposed).
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the generation is the same on Windows, macOS and Linux, as UC-F1-07 (linked above) says.
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a step runs again and does nothing twice, and two runs give the same bytes.

## ☑️ Acceptance criteria

1. **Given** a confirmed summary for the Python pack with its `default` toolchain and Claude Code, **when** the generation ends in a temporary folder, **then** the project passes the commands of that toolchain (`uv sync`, `uv run ruff check`, `uv run mypy` and `uv run pytest`) and holds `CLAUDE.md` and a manifest. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
2. **Given** a `harness.yaml` whose `languages` entry for a pack is `{id, toolchain}` with a non-default toolchain, **when** the generation ends, **then** the skeleton is the one of that toolchain and the project passes that toolchain's commands. ([📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
3. **Given** the TypeScript pack, **when** the generation ends, **then** `pnpm install`, `pnpm run lint`, `pnpm run test` and `pnpm run build` pass. ([📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
4. **Given** the generation ends, **when** `hscaffold doctor` runs, **then** it reports the project healthy and exits with code 0, and the manifest of each scope lists each managed file with its hash. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
5. **Given** `NO_COLOR` or no terminal, **when** the generation runs, **then** the progress is plain text, one line when a step starts and one when it ends, with no escape code and no question asked. ([📌 REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
6. **Given** a failure in the third step, **when** the command exits, **then** steps one and two are recorded `done`, the third `failed` with its cause, and no half-written file remains. ([📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
7. **Given** a file that exists and is not in a manifest, **when** a step would write it, **then** the step fails, names the file and leaves it unchanged. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
8. **Given** a Git host or a project-management tool whose adapter is not built, **when** the generation runs, **then** its step is `skipped` with the reason "adapter not available yet" and the exit code is 0. ([📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
9. **Given** a summary that is not confirmed, **when** `init` ends, **then** the generation did not start and the folder is as it was. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
10. **Given** the generation of any setup, **when** the files are listed, **then** no key of `harness.yaml` and no generated file holds a credential. ([📏 BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))

## 🚫 Out of scope

- The wizard steps and their prompts, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The summary, its confirmation and the writing of `harness.yaml`, see [T2.06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The replay with `--config harness.yaml`, see [T2.08](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The resume of an interrupted setup and the recording of the setup state, see [T2.09](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The rules, convention tests and hooks a pack brings and the specifications folder, see [P3](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).
- The Git host, project-management and credential adapters and the CI file, see [P4](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).

## 🧐 Assumptions

- The interface of T2.01 to T2.04, T2.10 and T2.11 is not committed on `origin/develop` yet (planner facts), so the calls to the registry, the packs and the adapters are read from I-T02-01 and the pages of T07, and checked at planning.
- The step order, the exit code 130 on Ctrl+C, the refusal to overwrite an unmanaged file, the `git-init` that never commits and never adds a remote, and the files of each skeleton are "(Proposed)" in UC-F1-07 and S-F1-04, and are taken as written for the reviewer to check.
- The recording of the setup state is T2.09, so this ticket records each step's outcome through the interface of E-F1-02 and does not build the resume. The `--dry-run` option of UC-F1-07 is not in the roadmap row, so it is left out.
- Criteria 1 to 3 run the generated project's commands in a temporary folder on the machine that runs the tests; passing on Windows, macOS and Linux is judged by CI, not by this ticket.
- Criterion 8 covers the Git host and the project-management steps, since their adapters come in P4 (phase page); the harness files of the four AI coding tools come from P1.
