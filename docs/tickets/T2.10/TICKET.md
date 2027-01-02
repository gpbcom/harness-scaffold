# 🎫 T2.10: Question catalogue of the requirements interview, functional and technical, and its coverage of the source project

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.10](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06), no fixed dates (sprints are ordering groups): The two packs, their combination and the interview
- **Epic:** [E2.3 Requirements interview](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the question catalogue, functional and technical, with its coverage of the source project's technical topics, the interview skill rendered for each AI coding tool, `INTERVIEW.md`, and the technical answers carried into `harness.yaml`

## 🔭 What it delivers

- The question catalogue as data of the tool: one topic per section, each with its questions, its proposed options with the recommended one first, and the `harness.yaml` key its answer sets, if any, as [📋 Question catalogue](../../specs/02-functional/f11-requirements-interview/question-catalogue.md) and [🗃️ E-F11-02 Question catalogue](../../specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md) describe it.
- The pages `question-catalogue.md` and `technical-coverage.md` of F11, written with the catalogue (they are the two pages the roadmap lists as not yet written), as [🧭 Technical coverage of the source project](../../specs/02-functional/f11-requirements-interview/technical-coverage.md) describes the second.
- The options a language pack adds to the catalogue, shown only when the pack is chosen, through a catalogue fragment of the pack ([🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)).
- The mapping of every technical topic of the source project's specifications, design pages, rules and harness to a topic of the catalogue, as a file of the tool ([🗃️ E-F11-05 Technical coverage](../../specs/02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md)), and the coverage test that fails and names a technical topic with no catalogue topic.
- The condition under which a topic is asked, so that a topic only for a graphical interface is asked only when the project declares one.
- The work lands in `src/hscaffold/modules/setup/`, `src/hscaffold/packs/`, `src/hscaffold/config/` and `tests/setup/`, as the roadmap row states.

## 📚 Features, use cases and business rules

- [📝 UC-F11-02 Define the functional requirements](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)
- [📝 UC-F11-03 Define the technical requirements](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)
- [🗃️ E-F11-02 Question catalogue](../../specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md)
- [🗃️ E-F11-03 Topic](../../specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md)
- [🗃️ E-F11-05 Technical coverage](../../specs/02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md)
- [📏 BR-F11-02 The technical catalogue covers every technical topic the source project covers](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)
- [📏 BR-F11-04 One question at a time, with its options and the recommended one first](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [📏 BR-F11-05 Graphical-interface topics are asked only of a project that has one](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md)
- [📜 D30 A requirements interview skill whose record generates the specifications](../../specs/06-decisions/product/d30-requirements-interview-skill.md)
- [📜 D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering](../../specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places the interview's code under `modules/` and the pack's data in the pack's folder, below `src/hscaffold/`, with no logic in `commands/`.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the interface through which a pack adds options to the catalogue.

## 🖥️ Screens touched

- ➖ No screen: the ticket delivers the catalogue and its coverage test as data and code of the engine and changes no front end. The screens of the interview, S-F11-01 and S-F11-02, are built by T2.11 and T2.12.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications it builds on give it a measure.

## ☑️ Acceptance criteria

1. **Given** the catalogue shipped with the tool, **when** it is loaded, **then** every topic has at least one question and every question at least one option, and the recommended option of a question comes first. ([📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [📝 UC-F11-03](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md))
2. **Given** the functional part of the catalogue, **when** the interview reads it, **then** the topics hold their questions, options and the `harness.yaml` key each answer sets, if any. ([📝 UC-F11-02](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md))
3. **Given** a technical topic of the project the engine was extracted from in the mapping that has no topic of the catalogue, **when** the coverage test runs, **then** it fails and names that topic. ([📏 BR-F11-02](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md), [📝 UC-F11-03](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md))
4. **Given** the mapping and the catalogue as shipped, **when** the coverage test runs, **then** it passes, every technical topic of the source project in the mapping maps to a topic the catalogue holds. ([📏 BR-F11-02](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md), [📝 UC-F11-03](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md))
5. **Given** a topic that is only for a graphical interface, **when** the project declares no graphical interface, **then** the topic is not asked, and **when** it declares one, **then** it is asked. ([📏 BR-F11-05](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md), [📝 UC-F11-02](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md))
6. **Given** a language pack that adds options to a topic, **when** the pack is not chosen, **then** its options do not appear, and **when** it is chosen, **then** they appear after the catalogue's own. ([📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [📝 UC-F11-03](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md))
7. **Given** the pages `question-catalogue.md` and `technical-coverage.md` of F11, **when** the ticket is done, **then** both are written with the catalogue and the mapping. ([📏 BR-F11-02](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md), [📝 UC-F11-03](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md))

## 🚫 Out of scope

- The interview skill rendered for each AI coding tool and the writing of `INTERVIEW.md`, see [T2.11](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The check of the record, the resume, and the technical answers carried into `harness.yaml`, see [T2.12](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The wizard that skips a key the interview already wrote, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The language packs themselves, see [T2.01, T2.02 and T2.03](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The re-check of the mapping against the source project's specifications of that day, see [P10](../../specs/00-vision/roadmap/phases/README.md).
- The generation of the specification pages from `INTERVIEW.md`, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The catalogue and the coverage mapping are placed in `src/hscaffold/modules/setup/`, as the roadmap row states. [E-F11-02](../../specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md) and [E-F11-05](../../specs/02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md) name `src/hscaffold/modules/interview/` as a (Proposed) place, and the [repository layout](../../specs/03-technical/repository-layout.md) has no such folder. The roadmap wins, and the exact sub-folders are fixed in the plan.
- The mapping of the source project's topics, the topic IDs, the questions, the options, the conditions and the keys are all "(Proposed)" in the F11 pages and wait for the owner. They are built as those pages state them, and none is treated as confirmed.
- The roadmap row says the mapping is "a file of the tool, set in the ticket (Proposed)". It is built as the YAML data file `coverage/<project>.yaml` that E-F11-05 describes, the most conservative reading.
- The catalogue's `interview.yaml` fragment of a language pack is "(Proposed)" in the F11 pages. It is built so that a pack only adds options after the catalogue's own, as those pages state.
- [❓ Q7](../../specs/07-questions/q7-several-language-packs-in-one-project.md) is open: whether the questions a pack adds are asked once per pack when a project uses several is not settled here.
- The graphical-interface condition is read from a project's declaration of a graphical interface, as BR-F11-05 states; the key that holds it (`gui` in the F11 catalogue page) is "(Proposed)".
