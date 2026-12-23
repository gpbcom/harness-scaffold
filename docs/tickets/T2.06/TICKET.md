# 🎫 T2.06: Summary and `harness.yaml` written

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07), no fixed dates (sprints are ordering groups): the setup, end to end, and the interview's answers feeding it
- **Epic:** [E2.2 Setup wizard](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the wizard, the summary and `harness.yaml`, the generation with progress bars, the replay and the resume

## 🔭 What it delivers

- The summary of what the setup will write, built from the answers and the packs and adapters (answers, tools found and missing, folders, files grouped by pack, adapter and module), with the question "Write these files? [y/N/e]" whose default is no, as [S-F1-03 Summary](../../specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md#mock-up) and [UC-F1-06 Confirm the summary and save `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#main-flow) state.
- The refusal: answering no prints "Nothing was written." and leaves the folder as it was, and "edit" returns to the step to change, as [BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md) and [UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#alternative-flows) state.
- `harness.yaml` saved with every answer and no credential once the summary is confirmed, written to a temporary name and renamed, as [BR-F1-02](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) and [UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#error-flows) state.
- The configuration model taking a `languages` entry `{id, toolchain}` as well as a bare pack id, the toolchain chosen in T2.05 written that way when it is not the pack's default, and a toolchain its pack does not declare refused with the pack's toolchains named, as [E-F1-01 Harness configuration](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) and [D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) state.
- The code in `src/hscaffold/modules/setup/` and `src/hscaffold/models/config/`, its tests in `tests/setup/`, as the roadmap row names them and [Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout) lays them out.

## 📚 Features, use cases and business rules

- [📝 UC-F1-06 Confirm the summary and save `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)
- [📏 BR-F1-01 Nothing is written before the summary is confirmed](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)
- [📏 BR-F1-02 Every answer is saved in `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)
- [📏 BR-F1-06 No credential is ever written to `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T09-01 Rich prompts, summaries and progress bars](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)
- [📜 D12 Wizard and configuration file, equal paths](../../specs/06-decisions/product/d12-wizard-and-configuration-file.md)
- [📜 D19 Credentials in the OS keyring, overridden by environment variables](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `modules/setup/` holds the summary and the writing of `harness.yaml`, `models/config/` the configuration model, and `commands/` holds no logic.
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the keys the answers are saved under, the `languages` entry as a pack id or `{id, toolchain}`, and the file the model loads and writes back unchanged.

## 🖥️ Screens touched

- ➖ No screen: the summary of S-F1-03 is a terminal screen whose page file name, s-f1-03-summary.md, does not match the screen page pattern, so it cannot be linked.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): the summary is built in memory in under two seconds for the four AI coding tools and two packs, as the non-functional notes of UC-F1-06 (linked above) say (Proposed).
- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): warnings carry the words `[warn]` and `[fail]`, the default of no is stated as "default n", and no escape code is printed in a piped output or under `NO_COLOR`, as S-F1-03 (linked above) says.

## ☑️ Acceptance criteria

1. **Given** all answers, **when** the summary shows, **then** it lists every file to be written and the folder is unchanged. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))
2. **Given** the person answers no or presses Enter, **when** the command ends, **then** "Nothing was written." is printed, the folder holds no new file and the exit code is 0. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))
3. **Given** the person answers yes, **when** the step ends, **then** `harness.yaml` exists, the model of P0 loads it, and it writes back unchanged. ([📏 BR-F1-02](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))
4. **Given** the answers, **when** `harness.yaml` is read, **then** no key holds a secret. ([📏 BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))
5. **Given** the person answers "edit", **when** the step is chosen, **then** the wizard returns to it and shows the summary again, and nothing is written meanwhile. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))
6. **Given** `harness.yaml` cannot be written, **when** the person confirms, **then** the file and the cause are named, no setup state is created, no partly written file is left and the exit code is non-zero. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))
7. **Given** Python is chosen with its default toolchain and TypeScript with `npm`, **when** `harness.yaml` is saved, **then** `languages` holds `python` as a bare id and `{id: typescript, toolchain: npm}`, and the model loads both. ([📏 BR-F1-02](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))
8. **Given** a `languages` entry whose toolchain its pack does not declare, **when** the model validates it, **then** it is refused with the pack's toolchains named. ([📏 BR-F1-02](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))
9. **Given** two sources claim the same file, **when** the summary is built, **then** the file and both sources are named, the person returns to the step that chose them and nothing is written. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))

## 🚫 Out of scope

- The generation of the skeleton and the harness with progress bars, and the state it follows, see [T2.07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The replay with `--config harness.yaml`, see [T2.08](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The resume of an interrupted setup, see [T2.09](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The wizard steps and their prompts, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The writing of the interview's technical answers to `harness.yaml`, see [T2.12](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).

## 🧐 Assumptions

- The items marked "Proposed" in UC-F1-06 and S-F1-03 (`--dry-run`, saving the answers to a file after a no, the temporary name and rename, the "from the interview" mark, the setup state file, the `l` action, the two-second summary) are taken as written, and the reviewer checks them.
- The setup state of E-F1-02 and the `--dry-run` option are not named by the roadmap row for this ticket, so the criteria do not require them: the state belongs to T2.07 and T2.09, and `--dry-run` is left to the plan if the row's files allow it.
- The roadmap row names no business rule beyond BR-F1-01, BR-F1-02 and BR-F1-06. BR-F1-04 is re-checked by UC-F1-06 before writing, and is kept to the checks of T2.05.
- The screen page of S-F1-03 is named `s-f1-03-summary.md`, which the checker's screen pattern (`s-fNN-MM`, two digits) refuses, so Screens touched says no screen. The page is linked in "What it delivers".
- "Pass on Windows, macOS and Linux" is judged by CI, not by this ticket.
