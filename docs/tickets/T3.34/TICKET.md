# 🎫 T3.34: Glossary and terminology drift

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.34](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.5 Specification safety checks](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the clarification question, the wording, glossary, drift, contradiction and measurability checks, `spec impact` and change proposals as deltas, all asking and never refusing

## 🔭 What it delivers

- The terminology check of [UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md): a term the changed pages use that is absent from the glossary, and a second word for a term the glossary defines, each reported as a question with the recommended word first, in `src/hscaffold/module/spec/glossary/`.
- The drift check over the whole corpus: a word the corpus uses in another sense, or another spelling of a term, reported as a question, as [BR-F4-10](../../specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md) states.
- The glossary term model, with its `term`, `definition`, `aliases` and `pages` fields read from the glossary page, in `src/hscaffold/model/module/spec/glossary/term/`, as [E-F4-04](../../specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md) states.
- Each finding is a clarification question ([E-F4-06](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)), never a refusal and never a change of the exit code, as [BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) and [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) state.
- The tests in `tests/module/spec/glossary/`.

## 📚 Features, use cases and business rules

- [📝 UC-F4-08 Check the wording and terminology of a change](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)
- [📏 BR-F4-10 One term, one word](../../specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md)
- [📏 BR-F4-08 The semantic checks ask, and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [🗃️ E-F4-04 Glossary term](../../specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md)
- [🗃️ E-F4-06 Clarification question](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications (F4), and `command/` holds no logic, each command class calling a module.

## 🖥️ Screens touched

- The ticket touches no screen: it builds no front end, and the questions are shown by the clarification questions screen (S-F4-02), which T3.32 builds.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#statement): NFR-PERF-03, the check of 1,000 specification pages in under 10 seconds (Proposed), which the glossary and drift checks, reading the whole corpus, must keep.

## ☑️ Acceptance criteria

1. **Given** a page that uses a term absent from the glossary, **when** the glossary check runs, **then** one question lists the options, with adding it to the glossary or the nearest term first as the recommended one. ([📏 BR-F4-10](../../specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
2. **Given** two words for one glossary term, **when** the check runs, **then** one question names both pages and offers the glossary's word first, an alias, or a new term. ([📏 BR-F4-10](../../specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
3. **Given** a word the glossary lists as an alias, **when** the check runs, **then** it passes and a hint suggests the main word. ([📏 BR-F4-10](../../specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
4. **Given** a word the corpus uses in another sense or another spelling of a term, **when** the drift check runs over the whole corpus, **then** it is reported as a question. ([📏 BR-F4-10](../../specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
5. **Given** a project with no glossary, **when** the check runs, **then** it asks once and nothing else. ([📏 BR-F4-10](../../specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
6. **Given** an unreadable glossary page, **when** the check runs, **then** the glossary and drift checks are skipped with one warning naming the page and the others run. ([📏 BR-F4-10](../../specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
7. **Given** no terminal, **when** the check runs, **then** each question is a warning line and the exit code is unchanged. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
8. **Given** a tree with only terminology findings, **when** the check runs, **then** the exit code is `0` and no page changes. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
9. **Given** the answer "keep as it is", **when** the check runs again on the same text, **then** the question is not asked again. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))

## 🚫 Out of scope

- The wording rules and measurable quality words, see [T3.33](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The clarification question, its screen and its flow, see [T3.32](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The contradictions across the specifications, see [T3.36](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- `spec impact`, see [T3.35](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The keys `specs.glossary`, `specs.checks`, the glossary table columns and the field names of E-F4-04 are Proposed in the specifications; the ticket takes them as written, to be confirmed by the owner.
- The roadmap row lists no use of an AI coding tool for this check; the detection is deterministic, the most conservative option, as UC-F4-08 states.
- UC-F4-08 gives about 1,000 pages in under 20 seconds and NFR-PERF-03 gives under 10 seconds; the stricter 10 seconds is taken.
- The question model and its rendering come from T3.32, taken as merged since sprint S10 follows the tickets it builds on; this ticket only produces findings in that form.
- The glossary page location and the list of ordinary English exceptions are Proposed in BR-F4-10; no default glossary content is invented.
