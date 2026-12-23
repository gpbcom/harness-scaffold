# 🎫 T2.09: Resume of an interrupted setup

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.09](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07), no fixed dates (sprints are ordering groups): The setup, end to end, and the interview's answers feeding it
- **Epic:** [E2.2 Setup wizard](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the wizard, the summary and `harness.yaml`, the generation with progress bars, the replay and the resume

## 🔭 What it delivers

- The setup step of E-F1-02 recorded as each step ends, in the setup state `.hscaffold/setup.json` (Proposed), written to a temporary name and renamed after each change, as [🗃️ E-F1-02 Setup step](../../specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) states.
- A run interrupted at any step that continues from the first step not done: a `running` or `failed` step is treated as `pending`, its leftover temporary files are removed, and a `done` step is skipped, as [📝 UC-F1-09 Resume an interrupted setup](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) states.
- A step recorded `done` only after all its files are written, so that a resume ends with the same files as an uninterrupted run, as [📏 BR-F1-05 Each step can run again and skips what is done](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) states.
- The refusals of the resume: a `harness.yaml` whose hash differs from the one recorded in the state, and a damaged state, each naming its file (Proposed in UC-F1-09).
- The code in `src/hscaffold/modules/setup/` and its tests in `tests/setup/`, following [🗂️ Repository layout](../../specs/03-technical/repository-layout.md).

## 📚 Features, use cases and business rules

- [📝 UC-F1-09 Resume an interrupted setup](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)
- [📏 BR-F1-05 Each step can run again and skips what is done](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)
- [🗃️ E-F1-02 Setup step](../../specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md)
- [📏 BR-F1-02 Every answer is saved in `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)
- [📏 BR-F1-03 A replay asks no question](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)
- [📏 BR-F1-04 `init` refuses a folder that holds a project](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/modules/setup/` holds "init: wizard, summary, generation, replay, resume (F1)".
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): the requirement that BR-F1-05 applies to the setup.

## 🖥️ Screens touched

- ➖ No screen: this ticket changes no front end (`frontend/`). It builds the terminal output of the generation progress (S-F1-04), whose page is named `s-f1-04-*.md` and so does not match the `s-f01-NN-*` pattern that the checker accepts for a screen link.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-04 (a stop loses at most the step in progress) and NFR-REL-01 (a second run changes no file); half-written managed files after an interrupted run: 0.

## ☑️ Acceptance criteria

1. **Given** a run killed during the third step, **when** `hscaffold init` runs again, **then** the first two steps are skipped and the result equals that of an uninterrupted run, byte for byte. ([📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [📝 UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md))
2. **Given** a step recorded `running` or `failed`, **when** the resume starts, **then** that step is run again from its start after its leftover temporary files are removed, and it is recorded `done` only after all its files are written. ([📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [📝 UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md))
3. **Given** a step that wrote its files but was killed before it was recorded, **when** the setup resumes, **then** the step runs again and rewrites the same bytes. ([📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [📝 UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md))
4. **Given** a finished setup, **when** `hscaffold init` runs, **then** it is refused and no file changes. ([📏 BR-F1-04](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [📝 UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md))
5. **Given** a setup whose `harness.yaml` changed since the stop, or whose state does not parse, **when** `hscaffold init` runs, **then** it stops, names the file and writes nothing. ([📏 BR-F1-02](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [📝 UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md))
6. **Given** no terminal, or `--config`, **when** a resume is found, **then** it resumes without a question. ([📏 BR-F1-03](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [📝 UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md))
7. **Given** the resume ends, **when** the last step is `done`, **then** the setup state is removed, so that two setups leave identical folders. ([📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [📝 UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md))

## 🚫 Out of scope

- The generation itself, its progress bars and the screens S-F1-04 and S-F1-05, see [T2.07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The replay from `harness.yaml`, see [T2.08](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The summary and the writing of `harness.yaml`, see [T2.06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The report of a file of a `done` step deleted by hand, which is `hscaffold doctor`, see [P1](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md).

## 🧐 Assumptions

- The state file `.hscaffold/setup.json`, the engine version in the state, the refusals on a changed `harness.yaml` or a damaged state, and the absence of a dedicated resume option are Proposed in E-F1-02 and UC-F1-09: they are built as written, and the owner may change them.
- The roadmap row says the ticket builds on the steps of generation (T2.07) and the summary (T2.06) in the same sprint; sprints are ordering groups, so the ticket records and reads steps through the interface the generation exposes, and this ticket does not build the steps themselves.
- The exit code of Ctrl+C (130) is Proposed in S-F1-04 and belongs to T2.07; this ticket only requires that a stopped step stays `running` for the next run.
- The machines the criteria run on are those of the roadmap (Windows, macOS and Linux); no other measure is given for the resume's duration, so none is fixed here.
