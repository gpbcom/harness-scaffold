# 🎫 T3.33: Wording rules and measurable quality words

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.33](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.5 Specification safety checks](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the clarification question, the wording, glossary, drift, contradiction and measurability checks, `spec impact` and change proposals as deltas, all asking and never refusing

## 🔭 What it delivers

- The wording check of [UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md): a requirement uses SHALL or MUST and has a scenario, no `TBD` is left, a statement stays under a length limit, and the vague words of `specs.wording` (Proposed) are flagged, in `src/hscaffold/module/spec/wording/`.
- The measure check of [BR-F4-09](../../specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md): a quality requirement or quality word with no measure and no target is asked about.
- Each finding as a clarification question naming the page and line, with JSON output, as [BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) states.
- The tests in `tests/module/spec/wording/`.

## 📚 Features, use cases and business rules

- [📝 UC-F4-08 Check the wording and terminology of a change](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)
- [📏 BR-F4-09 A quality requirement gives its measure and its target](../../specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)
- [📏 BR-F4-08 The semantic checks ask, and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [🗃️ E-F4-06 Clarification question](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `module/spec/` holds the specifications (F4), `model/` their models, and `tests/` mirrors `src/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and the terminal output of the questions is delivered by T3.32.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a requirement that says "SHOULD respond quickly" with no scenario, **when** the wording check runs, **then** it raises questions for the missing SHALL or MUST, the missing scenario and the word "quickly", each naming the page and line, and the exit code is unchanged. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
2. **Given** a page with `TBD`, **when** the check runs, **then** a question is raised and no page changes. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
3. **Given** a statement over the length limit, **when** the check runs, **then** a question is raised, the limit being data and never code. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
4. **Given** "The tool is fast", **when** the measure check runs, **then** one question asks which measure and which target, the recommended option first. ([📏 BR-F4-09](../../specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
5. **Given** "The preview appears in under 3 seconds for 300 files", **when** the measure check runs, **then** nothing is raised, and a requirement a test proves true or false needs no target. ([📏 BR-F4-09](../../specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
6. **Given** no terminal, **when** the check runs, **then** each question is a warning line and the exit code is unchanged. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
7. **Given** `--format json`, **when** the check runs, **then** the questions are a list apart from the findings. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
8. **Given** a check not listed in `specs.checks`, **when** `hscaffold spec check` runs, **then** it does not run. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))
9. **Given** the existing tests, **when** they run, **then** they pass as they are. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md))

## 🚫 Out of scope

- The clarification question, its listing and asking, see [T3.32](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The glossary and terminology drift, see [T3.34](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- `spec impact`, see [T3.35](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The contradiction check, see [T3.36](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The ticket graph gives T3.33 the prerequisites of the sprint before its own; they are taken as merged on `develop`, T3.32's clarification question among them.
- `specs.wording`, `specs.checks` and the command name `hscaffold spec check` are Proposed in the specifications; the ticket takes them as written, to be confirmed by the owner.
- The default length limit of 60 words and the default vague words ("quickly", "user-friendly", "etc.", "as appropriate") are Proposed in UC-F4-08; they are taken as defaults held as data.
- The roadmap row gives the epic E3.5 as for T3.32; its text is taken from that ticket.
