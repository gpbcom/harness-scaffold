# 🎫 T2.13: The `init` command wired end to end, with the resume

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.13](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s08) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S08](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s08), no fixed dates (sprints are ordering groups): The setup, end to end, interactive and replayed
- **Epic:** [E2.2 Setup wizard](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the wizard, the summary and `harness.yaml`, the generation with progress bars, the replay and the resume, and the `init` command that runs them end to end

## 🔭 What it delivers

- `hscaffold init` runs the setup in one command: the welcome and the steps of T2.05, then the summary and its confirmation of T2.06 with `harness.yaml` saved, then the generation of T2.07 with its progress bars and its done screen, as [FL-F1-01](../../specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md) and [D10](../../specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md) state.
- An `init` started on an interrupted setup resumes it through T2.09 before asking anything, as [UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and [BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) state.
- Nothing is written before the summary is confirmed, and refusing it leaves the folder as it was, as [BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md) states.
- The wizard and the configuration file as equal paths to the same setup, as [D12](../../specs/06-decisions/product/d12-wizard-and-configuration-file.md) states.
- The code is in `src/hscaffold/commands/` and `src/hscaffold/modules/setup/`, with its tests in `tests/e2e/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places them.

## 📚 Features, use cases and business rules

- [📝 UC-F1-01 Start the setup wizard](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)
- [📝 UC-F1-02 Choose the languages](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md)
- [📝 UC-F1-03 Choose the Git host and the project-management tool](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md)
- [📝 UC-F1-04 Choose the AI coding tools and their scope](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)
- [📝 UC-F1-05 Choose the modules](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md)
- [📝 UC-F1-06 Confirm the summary and save `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)
- [📝 UC-F1-07 Generate the skeleton and the harness](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)
- [📝 UC-F1-09 Resume an interrupted setup](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)
- [🔀 FL-F1-01 Set up an empty project](../../specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md)
- [📏 BR-F1-01 Nothing is written before the summary is confirmed](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)
- [📏 BR-F1-05 Each step can run again and skips what is done](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)
- [📜 D10 `init` creates the harness and the project skeleton](../../specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md)
- [📜 D12 Wizard and configuration file, equal paths](../../specs/06-decisions/product/d12-wizard-and-configuration-file.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/modules/setup/` holds the init wizard, summary, generation, replay and resume, and `src/hscaffold/commands/` holds one Typer command class per command, `init` among them.
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): an `init` run again on a finished setup changes nothing.
- [📌 REQ-T09-01 Rich prompts, summaries and progress bars](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md): the prompts, the summary and the progress bars of the run.

## 🖥️ Screens touched

- 🖥️ S-F1-01 Welcome and machine check (`docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md`)
- 🖥️ S-F1-02 Wizard step (`docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md`)
- 🖥️ S-F1-03 Summary (`docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md`)
- 🖥️ S-F1-04 Generation progress (`docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md`)
- 🖥️ S-F1-05 Done and next steps (`docs/specs/02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md`)

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run changes no file, a write is whole or not at all, and a stopped long operation loses at most the step in progress (NFR-REL-01, NFR-REL-03, NFR-REL-04).

## ☑️ Acceptance criteria

1. **Given** an empty temporary folder, **when** a scripted `hscaffold init` runs, **then** it asks the questions, shows the summary, saves `harness.yaml` and generates a project that passes its packs' commands. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
2. **Given** a scripted `hscaffold init` that refuses the summary, **when** it ends, **then** the folder is as it was. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md))
3. **Given** an `init` killed during the generation, **when** `init` is run again, **then** it resumes through T2.09 before asking anything and finishes the steps left. ([📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [📝 UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md))
4. **Given** the `harness.yaml` saved by an `init`, **when** T2.08 replays it in another folder, **then** the files are the same. ([📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [📝 UC-F1-07](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md))
5. **Given** the welcome, the wizard steps, the summary, the progress and the done screen, **when** `init` runs, **then** they are shown in that order by one command. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-01](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md))

## 🚫 Out of scope

- The wizard steps and their prompts, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The summary and the writing of `harness.yaml`, see [T2.06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The generation with its progress bars, see [T2.07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The replay from `harness.yaml` with no question, see [T2.08](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s08).
- The resume state itself, see [T2.09](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The Git host and project-management adapters, see [P4](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).

## 🧐 Assumptions

- The roadmap row names UC-F1-01 to UC-F1-07 and UC-F1-09; each is linked, and the screens S-F1-01 to S-F1-05 are taken from the phase table, which assigns them to P2 as a whole.
- The ticket wires the pieces of T2.05 to T2.09 and builds none of them again; it takes them as the roadmap describes them.
- The roadmap row gives no exit code for a refused summary; none is fixed here.
- The reliability page is Proposed, and the ticket keeps its measures only for the writes of `harness.yaml` and of the generated files.
- UC-F1-03 and UC-F1-05 choices are saved with their adapters coming in P4 and later (Proposed in the phase page); `init` only asks them.
