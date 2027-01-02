# 🎫 T2.12: Interview check, resume, and the technical answers carried into `harness.yaml`

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.12](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07), no fixed dates (sprints are ordering groups): The setup, end to end, and the interview's answers feeding it
- **Epic:** [E2.3 Requirements interview](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the question catalogue, the interview skill rendered for each AI coding tool, `INTERVIEW.md`, and the technical answers carried into `harness.yaml`

## 🔭 What it delivers

- The check of the interview record: every topic is answered, left open or not applicable with its reason, and a topic with none is named and makes the check exit non-zero, as [BR-F11-01](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md) and [UC-F11-05](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) state.
- The coverage report of the interview, as [S-F11-02](../../specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md) describes it.
- The resume of a paused interview, which continues at the first unanswered question with every earlier answer intact, as [UC-F11-04](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md) states, and the revisit of a topic after a change, as [UC-F11-06](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md) states.
- The technical answers that have a `harness.yaml` key, written there after validation, so that the wizard of T2.05 does not ask them again, as [FL-F11-02](../../specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md) and [BR-F11-07](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md) state.
- The confirmation of the record by the person before anything is generated from it, as [UC-F11-05](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) states.
- The code is in `src/hscaffold/modules/setup/`, `src/hscaffold/config/` and `src/hscaffold/commands/`, with tests in `tests/setup/` and `tests/e2e/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places them.

## 📚 Features, use cases and business rules

- [📝 UC-F11-04 Pause and resume an interview](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)
- [📝 UC-F11-05 Review and confirm the interview record](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)
- [📝 UC-F11-06 Revisit a topic after a change](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)
- [📝 UC-F11-07 Interview the team of an existing project](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)
- [📏 BR-F11-01 Every topic is answered, left open or not applicable with its reason](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
- [📏 BR-F11-07 A technical answer already given is not asked again by the setup wizard](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)
- [🔀 FL-F11-02 From the technical answers to the project setup](../../specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)
- [🗃️ E-F11-01 Interview record](../../specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [🗃️ E-F11-03 Topic](../../specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md)
- [🗃️ E-F11-04 Answer](../../specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/modules/setup/` holds the wizard, summary, generation, replay and resume, and `src/hscaffold/config/` reads, validates and writes `harness.yaml`.
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md): the model that validates a technical answer before it is written to `harness.yaml`.
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): a review run twice with no change leaves the file unchanged.
- [📌 REQ-T09-06 Errors that say what to do](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md): an invalid value in `harness.yaml` prints the field, the value and the expected values, and exits with code 2.

## 🖥️ Screens touched

- [🖥️ S-F11-02 Interview coverage report](../../specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run changes no file, a write is whole or not at all, and a stopped long operation loses at most the step in progress (NFR-REL-01, NFR-REL-03, NFR-REL-04).

## ☑️ Acceptance criteria

1. **Given** a record with a topic that has no answer and no reason, **when** the check runs, **then** it exits non-zero and names the topic. ([📏 BR-F11-01](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [📝 UC-F11-05](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md))
2. **Given** a record whose topics are answered, left open or not applicable with their reasons, **when** the check runs, **then** the coverage report of the interview is shown. ([📏 BR-F11-01](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [📝 UC-F11-05](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md))
3. **Given** an interview killed midway, **when** it is started again, **then** it continues from the next question and the earlier answers are unchanged. ([📏 BR-F11-01](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [📝 UC-F11-04](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md))
4. **Given** a topic changed after a change in the project, **when** it is revisited, **then** the new answer is written, the old one is kept in its history and the record is back in review. ([📏 BR-F11-01](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [📝 UC-F11-06](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md))
5. **Given** a scripted interview, **when** it ends, **then** `harness.yaml` holds the answers for the keys of the catalogue and `hscaffold init` asks none of them. ([📏 BR-F11-07](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [📝 UC-F11-05](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md))
6. **Given** a record the person has not confirmed, **when** the check runs, **then** it is reported as not confirmed and nothing is generated from it. ([📏 BR-F11-01](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [📝 UC-F11-05](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md))

## 🚫 Out of scope

- The catalogue of questions and its coverage of the project the engine was extracted from, see [T2.10](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The interview skill rendered for each AI coding tool and the writing of `INTERVIEW.md`, see [T2.11](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The wizard's own steps and their skipping of a key already set, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The specifications generated from the interview record, see [T5.13](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The roadmap row names no screen page, and S-F11-02 is the only screen of F11 it mentions (the coverage report); S-F11-01, the question screen, belongs to T2.11.
- The names `hscaffold interview --review`, `--resume` and `--topic` are Proposed in the use cases, and the ticket does not fix them beyond the roadmap row.
- The roadmap row gives UC-F11-04 and UC-F11-06; UC-F11-07 is taken from the phase table, which lists T2.12 for it with T2.11.
- The reliability page is Proposed, and the ticket keeps its measures only for the writes of the record and of `harness.yaml`.
- The criterion for an unconfirmed record follows the row's "A record not confirmed is reported as such"; the specifications give no exit code for it, so none is fixed here.
