# 🎫 T3.38: Every persona and entity used, and named once

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.38](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.5 Specification safety checks](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the clarification question, the semantic checks, `spec impact` and change proposals as deltas, and the persona and entity usage and duplicate checks, which ask first and refuse while unanswered

## 🔭 What it delivers

- The usage check, in `src/hscaffold/module/spec/usage/`: each persona page and each entity page that no use case and no business rule cites, found from the ID graph, as [UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md) states.
- The duplicate check, in `src/hscaffold/module/spec/duplicate/`: persona pages compared two by two, then entity pages, by normalised names, glossary aliases, shared field names and shared use cases, as [BR-F4-14](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md) states.
- The confirmation of a candidate pair by an agent when an AI coding tool is set up, the pair kept as "possible" otherwise, as [UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md) states.
- One clarification question per finding, its options with the recommended one first and its answer recorded, as [E-F4-06](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md) states.
- The refusal of the change while a finding has no option picked: a failure line of the report and exit code `1`, as [D58](../../specs/06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md) states.
- The tests in `tests/module/spec/usage/` and `tests/module/spec/duplicate/`, in the layout of the [repository layout](../../specs/03-technical/repository-layout.md).

## 📚 Features, use cases and business rules

- [📝 UC-F4-12 Check that every persona and entity is used and named once](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md)
- [📝 UC-F4-03 Check the specifications](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)
- [📏 BR-F4-13 Every persona and every entity is used](../../specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md)
- [📏 BR-F4-14 Two pages never describe one persona or one entity](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md)
- [📏 BR-F4-08 The semantic checks ask, and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [📏 BR-F4-02 IDs never change and are never reused](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [🗃️ E-F4-06 Clarification question](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [🗃️ E-F4-04 Glossary term](../../specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md)
- [🗃️ E-F4-02 Specification ID](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [🔀 FL-F4-03 From a change to its clarifications](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md)
- [📜 D58 An unclear persona or entity refuses the change](../../specs/06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications (F4), and the code is in layers, each using only the ones below it.

## 🖥️ Screens touched

- [🖥️ S-F4-01: Specification check report](../../specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)
- [🖥️ S-F4-02: Clarification questions](../../specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md)

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): the checks of 1,000 specification pages end in under 10 seconds (NFR-PERF-03, Proposed).

## ☑️ Acceptance criteria

1. **Given** a persona page that no use case and no business rule cites, **when** `hscaffold spec check` runs, **then** one question names the page, with "cite it where it is used" first, then removing it and keeping it as it is. ([📏 BR-F4-13](../../specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
2. **Given** an entity page cited only by a business rule, **when** the check runs, **then** no question is raised for it. ([📏 BR-F4-13](../../specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
3. **Given** a project with no use case page, or a persona or entity marked out of scope in its capability, **when** the check runs, **then** no usage question is raised for it, and the duplicate check still runs. ([📏 BR-F4-13](../../specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
4. **Given** two entity pages named "Customer" and "Customers", **when** the check runs, **then** one question names both pages, with the options to merge them, keep both and say how they differ, or record one name as an alias. ([📏 BR-F4-14](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
5. **Given** two entity pages that share 80 % of their field names, two persona pages cited by exactly the same use cases, or a persona whose name the glossary lists as an alias of another, **when** the check runs, **then** one question names both pages and what they share. ([📏 BR-F4-14](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
6. **Given** a persona page and an entity page with the same name, **when** the check runs, **then** no question is raised for them. ([📏 BR-F4-14](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
7. **Given** a candidate pair, **when** an AI coding tool is set up, **then** an agent that clears the pair drops it and never picks an option, and **when** no tool is set up, the agent cannot be reached or it answers outside its brief, **then** the pair is shown as "possible". ([📏 BR-F4-14](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
8. **Given** no terminal and no recorded answer, **when** the check finds an unused persona or a pair, **then** the report holds a failure line naming the page, the question and the command that asks it, and the exit code is `1`. ([📏 BR-F4-13](../../specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
9. **Given** a question asked in a terminal, **when** the person skips it or gives a free answer that picks no option, **then** the finding is a failure and the exit code is `1`. ([📏 BR-F4-14](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
10. **Given** a finding answered once with one of its options, such as "keep as it is" or "they differ", **when** the check runs again with no terminal and no page concerned has changed, **then** it is not asked again, it passes, the exit code is the structural one and no page changed. ([📏 BR-F4-13](../../specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
11. **Given** an answer that proposes an edit, **when** the person approves it, **then** the edit is written, a merge also moving the citations to the page kept and never reusing the ID merged away, and **when** the person does not approve it, **then** nothing is written. ([📏 BR-F4-14](../../specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
12. **Given** `--format json`, **when** the check runs, **then** nothing is asked, the questions are listed apart from the findings with their recorded answers, and the exit code is `1` when a finding has no option picked. ([📏 BR-F4-13](../../specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))
13. **Given** the existing tests, **when** they run with this change, **then** they pass as they are. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-12](../../specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md))

## 🚫 Out of scope

- The clarification question flow itself, see [T3.32](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The glossary and terminology drift check, see [T3.34](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The contradictions across the specifications, see [T3.36](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The structural checks of `spec check`, see [T3.07](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The specification pages of this ticket (UC-F4-12, BR-F4-13, BR-F4-14, E-F4-06, S-F4-01, S-F4-02) are "proposed, waiting for the owner's confirmation" of their Proposed items. The 80 % field share, the comparison of shared use cases, `specs.checks`, `specs.duplicates`, the record folder `.hscaffold/clarifications/` and the command names are taken as written.
- S-F4-01 and S-F4-02 say a question never changes the exit code, and S-F4-02 that a question with no terminal is a warning. For these two checks D58, BR-F4-13, BR-F4-14 and UC-F4-12 are taken: an unanswered finding is a failure and the exit code is `1`.
- E-F4-06 lists no value of its `check` field for the usage or the duplicate check. The names of the two values are left to the plan and recorded there.
- The area of the ticket graph holds only the two check folders and their tests. Running them from `hscaffold spec check` needs wiring outside it, and `spec/README.md` says `spec check` passes no semantic check yet. The most conservative option is taken: the plan adds only the wiring these two checks need for UC-F4-12, and flags it for the reviewer.
- BR-F4-13's exceptions (no use case page yet, a page marked out of scope) are Proposed or give no format for the mark. The plan takes the narrowest reading of the mark and records it.
- The target of UC-F4-12 (under 10 seconds for 200 personas and 500 entities without an agent) is Proposed, as is NFR-PERF-03.
- Turning a check off in `specs.checks` is stated by UC-F4-12 and D58 but not by the roadmap row. It is delivered only if the key is already read when the ticket runs; otherwise the reviewer checks the gap.
