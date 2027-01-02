# 🎫 T2.11: Interview skill rendered for each AI coding tool, writing `INTERVIEW.md`

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.11](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06), no fixed dates (sprints are ordering groups): The two packs, their combination and the interview
- **Epic:** [E2.3 Requirements interview](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the question catalogue, functional and technical, with its coverage of the source project's technical topics, the interview skill rendered for each AI coding tool, `INTERVIEW.md`, and the technical answers carried into `harness.yaml`

## 🔭 What it delivers

- The `interview` skill, rendered as a managed file for each AI coding tool of the project at its scope, through the adapters of P1 ([I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), listed in the manifest, from a template rendered with the project's configuration ([REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)).
- The start of the interview as `/interview` in Claude Code or by `hscaffold interview` (Proposed names), on an empty project and on an existing one, as [UC-F11-01](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) and [UC-F11-07](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) state.
- One question at a time with its options, the recommended one first, as [BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) and [S-F11-01](../../specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) state.
- The writing of the answers to `INTERVIEW.md` ([E-F11-01](../../specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-04](../../specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)): each answer a decision, each topic left open an open question, a proposal staying a proposal until the person chooses it ([BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- The code in `src/hscaffold/modules/setup/`, `src/hscaffold/adapters/ai/` and `src/hscaffold/commands/`, with its tests in `tests/setup/` and `tests/contracts/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📝 UC-F11-01 Start the requirements interview](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)
- [📝 UC-F11-02 Define the functional requirements](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)
- [📝 UC-F11-03 Define the technical requirements](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)
- [📝 UC-F11-07 Interview the team of an existing project](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)
- [📏 BR-F11-01 Every topic is answered, left open or not applicable with its reason](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
- [📏 BR-F11-03 Only the person answers: a proposal stays a proposal until chosen](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📏 BR-F11-04 One question at a time, with its options and the recommended one first](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [🗃️ E-F11-01 Interview record](../../specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [🗃️ E-F11-04 Answer](../../specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [📜 D30 A requirements interview skill whose record generates the specifications](../../specs/06-decisions/product/d30-requirements-interview-skill.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): a `FileSpec` of kind `skill` is how an adapter installs the skill, and the adapter starts the interactive session.
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md): the scopes at which the skill is rendered.
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): a tool with no skill mechanism gets the instructions in its rules file, and the lack is reported.
- [📌 REQ-T07-01 Templates rendered with the project's configuration](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md): the skill is rendered from its template.
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md): `hscaffold interview` without a terminal exits with code 2 and asks nothing.

## 🖥️ Screens touched

- [🖥️ S-F11-01 Interview question](../../specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a project whose `ai-tools` lists each of the four AI coding tools, **when** the skill is installed, **then** its file is rendered for each tool at its scope and listed in the manifest. ([📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [📝 UC-F11-01](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md))
2. **Given** a scripted interview over a sample catalogue, **when** it ends, **then** `INTERVIEW.md` holds one section per topic, each answer a decision and each topic left open an open question. ([📏 BR-F11-01](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [📝 UC-F11-02](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md))
3. **Given** a proposal the person did not choose, **when** the record is written, **then** it is marked as a proposal and not as an answer. ([📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [📝 UC-F11-03](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md))
4. **Given** a topic, **when** the person leaves it open or marks it not applicable without a reason, **then** it is refused, and with a reason it is recorded. ([📏 BR-F11-01](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [📝 UC-F11-02](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md))
5. **Given** a question of the catalogue, **when** it is asked, **then** it shows one question with two to four options, the recommended one first, and a free answer. ([📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [📝 UC-F11-03](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md))
6. **Given** a folder that holds a project, **when** the interview starts, **then** it runs on the existing project with its findings shown as "(Proposed)" and the scan changes no file. ([📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [📝 UC-F11-07](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md))
7. **Given** no terminal, **when** `hscaffold interview` runs, **then** it exits with code 2 and asks nothing. ([📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [📝 UC-F11-01](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md))
8. **Given** the installed skill, **when** `hscaffold doctor` runs, **then** it reports the skill file healthy. ([📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [📝 UC-F11-01](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md))

## 🚫 Out of scope

- The question catalogue and its coverage of the source project's technical topics, see [T2.10](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The check of the record, the pause and resume, the revisit of a topic and the technical answers carried into `harness.yaml`, see [T2.12](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The generation of the specifications from `INTERVIEW.md`, see [T5.13](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The setup wizard that skips the answers already written, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).

## 🧐 Assumptions

- The names `/interview` and `hscaffold interview` are Proposed in the specifications, and are kept as written until the owner confirms them.
- The roadmap row lists UC-F11-01 to UC-F11-03 and UC-F11-07, BR-F11-03 and BR-F11-04, E-F11-01 and E-F11-04, and S-F11-01. BR-F11-01 is added because the roadmap's "done when" states its rule (a topic left open or not applicable only with its reason).
- The ticket reads a catalogue through the interface T2.10 builds: the tests use a sample catalogue, as the roadmap row says, so that it does not wait for T2.10.
- The four AI coding tools of the criteria are those whose adapters P1 delivers (Claude Code, Codex, Gemini CLI, Cursor), as the roadmap row says "each of the four tools". The Antigravity CLI adapter is not counted.
- The adoption scan of UC-F11-07 belongs to P7: this ticket proposes answers from the folder's files only where the specification gives the mapping, and a scan that is not built is reported, not invented. This is the most conservative reading.
- The screen S-F11-01 is a terminal screen shown by the AI coding tool's structured question, not a `frontend/` screen: no Playwright test applies.
- `hscaffold doctor` is built in P1 and reports skill files like any managed file.
