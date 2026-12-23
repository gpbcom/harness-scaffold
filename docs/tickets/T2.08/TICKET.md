# 🎫 T2.08: Replay from `harness.yaml` with no question

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.08](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07), no fixed dates (sprints are ordering groups): the setup, end to end, and the interview's answers feeding it
- **Epic:** [E2.2 Setup wizard](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the wizard, the summary and `harness.yaml`, the generation with progress bars, the replay and the resume

## 🔭 What it delivers

- `hscaffold init --config harness.yaml` replays the same setup and asks nothing, with or without a terminal, as [BR-F1-03 A replay asks no question](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md#statement) states.
- The file is loaded and every key validated, each language, Git host, project-management tool, AI coding tool and module is checked against the registry, and the folder is checked, in the order of [UC-F1-08 Replay a setup from `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow).
- The summary is printed without its question, since the file is the confirmation, then the generation of [UC-F1-07 Generate the skeleton and the harness](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md) runs and the done screen is printed, as [FL-F1-02 Replay a setup in CI](../../specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md) shows.
- Each pack is generated with the toolchain the file names, its default for a bare id, as [D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) states.
- An invalid or missing key, an unknown name or a field that would hold a secret ends non-zero with the field named, and never prompts, as the [error flows of UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows) and the [errors of FL-F1-02](../../specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md#errors) state.
- The replay is deterministic and its output plain without a terminal, as the [non-functional notes of UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#non-functional-notes) state.
- The code in `src/hscaffold/modules/setup/` and `src/hscaffold/commands/`, its tests in `tests/e2e/`, laid out as [Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout) says.

## 📚 Features, use cases and business rules

- [📝 UC-F1-08 Replay a setup from `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md)
- [📝 UC-F1-06 Confirm the summary and save `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)
- [📝 UC-F1-07 Generate the skeleton and the harness](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)
- [📝 UC-F1-09 Resume an interrupted setup](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)
- [🔀 FL-F1-02 Replay a setup in CI](../../specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md)
- [📏 BR-F1-03 A replay asks no question](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)
- [📏 BR-F1-01 Nothing is written before the summary is confirmed](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)
- [📏 BR-F1-04 `init` refuses a folder that holds a project](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)
- [📏 BR-F1-05 Each step can run again and skips what is done](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)
- [📏 BR-F1-06 No credential is ever written to `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [🗃️ E-F1-02 Setup step](../../specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md)
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T01-04 Logs on stderr, a stable stdout for scripts](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `modules/setup/` holds the setup, `commands/` holds no logic and calls a module.
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the keys the replay loads and validates.
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): the `init` command, its `--config` option and its exit codes.

## 🖥️ Screens touched

- ➖ No screen: S-F1-03, S-F1-04 and S-F1-05 are terminal screens whose page file names, s-f1-03-summary.md, s-f1-04-generation-progress.md and s-f1-05-done-and-next-steps.md, do not match the screen page pattern, so they cannot be linked.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): the same file and engine version give the same bytes, a second run changes no file, and an invalid file writes nothing (NFR-REL-01, NFR-REL-02, NFR-REL-07).

## ☑️ Acceptance criteria

1. **Given** a `harness.yaml` saved by T2.06, **when** `hscaffold init --config harness.yaml` runs in a second empty folder, **then** the two folders hold the same files, byte for byte, on Windows, macOS and Linux. ([📏 BR-F1-03](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [📝 UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md))
2. **Given** a `harness.yaml` whose `languages` entry for a pack is `{id, toolchain}`, **when** the replay ends, **then** that pack's skeleton is the one of the named toolchain. ([📏 BR-F1-03](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [📝 UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md))
3. **Given** a CI job with no terminal, **when** the command runs, **then** it never prompts, prints plain output and ends with code 0. ([📏 BR-F1-03](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [📝 UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md))
4. **Given** a file with an unknown language, an invalid value or a missing key, **when** the command runs, **then** it exits with code 2, names the field and the value, never prompts and leaves the folder unchanged. ([📏 BR-F1-03](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [📝 UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md))
5. **Given** a file with a field that holds a token, **when** the command runs, **then** it is refused, the field is named and the token is not printed. ([📏 BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [📝 UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md))
6. **Given** a folder that holds a project, **when** the command runs, **then** it exits with code 1, names the folder and changes nothing. ([📏 BR-F1-04](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [📝 UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md))
7. **Given** the command is run twice in the same folder, **when** the second run ends, **then** the files are unchanged and the exit code is not an error. ([📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [📝 UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md))

## 🚫 Out of scope

- The wizard steps and their prompts, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The summary, its confirmation and the writing of `harness.yaml`, see [T2.06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The generation itself, see [T2.07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The resume of an interrupted setup and the recording of the setup state, see [T2.09](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The Git host, project-management and credential adapters and the CI file, see [P4](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).

## 🧐 Assumptions

- The summary of T2.06 and the generation of T2.07 are not committed yet (planner facts), so the replay calls them through the interfaces those tickets deliver, and is planned to start after both merge.
- The `--dry-run` option, the copy of a file that is not the folder's own `harness.yaml`, and the refusal of answer options next to `--config` are "(Proposed)" in UC-F1-08 and are not in the roadmap row, so they are left out.
- The exit codes 1 and 2 are those of UC-F1-08, and the interrupted-setup resume of its alternative flow 4a is delivered by T2.09, not here.
- Byte-for-byte equality on the three systems is judged by CI, not by this ticket.
