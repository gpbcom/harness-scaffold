# 🎫 T3.36: Contradictions across the specifications

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.36](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.5 Specification safety checks](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the clarification question, the wording, glossary, drift, contradiction and measurability checks, `spec impact` and change proposals as deltas, all asking and never refusing

## 🔭 What it delivers

- The contradiction search of [UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md) in `src/hscaffold/module/spec/contradiction/`: from the ID graph, the pages that cite at least two of the same IDs, and among them the pairs whose numbers, limits, units, enum values or modal verbs next to the shared IDs differ.
- The confirmation of each candidate pair by an agent when an AI coding tool is set up, which sees only the two statements; with no tool, or an agent that cannot be reached or answers outside its brief, the pair is kept as "possible".
- Each remaining pair is one clarification question ([E-F4-06](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)): both statements with their pages and lines, and the options (the first page holds, the second holds, both hold for different cases, neither), the recommended one first.
- The search is a finding of `hscaffold spec check` and of `hscaffold spec contradictions` (Proposed), never a refusal and never a change of the exit code ([BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The tests in `tests/module/spec/contradiction/`.

## 📚 Features, use cases and business rules

- [📝 UC-F4-09 Find contradictions across the specifications](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md)
- [📏 BR-F4-08 The semantic checks ask, and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [🗃️ E-F4-06 Clarification question](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications (F4), and `command/` holds no logic, each command class calling a module.

## 🖥️ Screens touched

- The ticket touches no screen: it builds no front end, and the questions are shown by screen S-F4-02, which T3.32 builds.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#statement): NFR-PERF-03, the check of 1,000 specification pages in under 10 seconds (Proposed), which the search over the ID graph must keep without an agent.

## ☑️ Acceptance criteria

1. **Given** two pages that cite the same two IDs and give a timeout of 5 seconds and of 10 seconds, **when** the search runs, **then** one question shows both statements with their pages and lines. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md))
2. **Given** no AI coding tool, **when** the search runs, **then** the pair is kept as "possible" and shown. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md))
3. **Given** an agent that clears a pair, **when** the search runs, **then** that pair is not shown. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md))
4. **Given** an agent that cannot be reached or answers outside its brief, **when** the search runs, **then** the candidate is kept as "possible" and a warning says so. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md))
5. **Given** no terminal, **when** the search runs, **then** each question is a warning and the exit code is unchanged. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md))
6. **Given** the answer "both hold", **when** the search runs again, **then** the pair is not asked again unless a statement changes. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md))
7. **Given** a corpus with contradictions only, **when** `hscaffold spec check` runs, **then** the exit code is `0`. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md))
8. **Given** any run, **when** it ends, **then** no page changed. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md))
9. **Given** pages whose IDs check fails, **when** the search runs, **then** it is skipped for those pages with a warning naming them. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md))

## 🚫 Out of scope

- The clarification question, its screen and its flow, see [T3.32](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The wording rules and measurable quality words, see [T3.33](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Glossary and terminology drift, see [T3.34](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- `spec impact`, whose page-citing lookup the search reuses in spirit, see [T3.35](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Change proposals as deltas, see [T3.37](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The command `hscaffold spec contradictions`, the key `specs.checks` and the record `.hscaffold/clarifications/` are Proposed in the specifications; the ticket takes them as written, to be confirmed by the owner.
- The roadmap row lists no `src/hscaffold/command/` file for this ticket; the command class is taken as added with the others of `spec` and calling the module, and this ticket delivers the module.
- The question model and its rendering come from T3.32, and the ID graph from the checks of T3.07, taken as merged since sprint S10 follows the tickets it builds on.
- UC-F4-09 gives under 30 seconds for 1,000 pages without an agent (Proposed) and NFR-PERF-03 gives under 10 seconds for the checks; the stricter 10 seconds is taken.
- How values are extracted next to an ID is not specified beyond "numbers, limits, units, enum values and modal verbs"; the most conservative option is taken: report a candidate only when a value differs next to two shared IDs.
