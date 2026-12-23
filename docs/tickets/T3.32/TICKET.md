# 🎫 T3.32: Clarification questions in place of refusals

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.32](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.5 Specification safety checks](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the clarification question, the wording, glossary, drift, contradiction and measurability checks, `spec impact` and change proposals as deltas, all asking and never refusing

## 🔭 What it delivers

- The clarification question of [E-F4-06](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md): the check, the page and line, what looks fishy, the options with the recommended one first, and the answer, in `src/hscaffold/model/module/spec/clarification/`.
- The module that raises, lists, asks and records the questions, in `src/hscaffold/module/spec/clarification/`, as [BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) states.
- The questions of every semantic check listed apart from the failures of `spec check` (`src/hscaffold/module/spec/check/` and `src/hscaffold/command/spec/spec.py`), as [S-F4-02](../../specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md) shows; with no terminal they print as warnings.
- An answer applied only with the person's approval, as [FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md) draws.
- The tests in `tests/module/spec/clarification/`.

## 📚 Features, use cases and business rules

- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📏 BR-F4-08 The semantic checks ask, and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [🗃️ E-F4-06 Clarification question](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [🔀 FL-F4-03 From a change to its clarifications](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `module/spec/` holds the specifications (F4), `model/` their models, and `command/` one Typer command class per command, holding no logic.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and the terminal output of S-F4-02 is linked above among what it delivers.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a tree with only fishy findings, **when** `hscaffold spec check` runs in a terminal, **then** each finding is a question with the recommended option first, listed apart from the failures, and the exit code is 0. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [🔀 FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md))
2. **Given** a tree with one broken link and fishy findings, **when** the check runs, **then** it exits as it did for the link alone, and a check that fails today still fails. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [🔀 FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md))
3. **Given** no terminal, **when** the check runs, **then** each question prints as one warning line with its options, nothing is asked and nothing is changed. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [🔀 FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md))
4. **Given** a question with fewer than two options or whose recommended option is not first, **when** it is built, **then** the engine refuses it. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [🔀 FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md))
5. **Given** the person chooses an option, **when** the edit is shown, **then** it is written only after the person approves it, and declining or Ctrl-C writes nothing. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [🔀 FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md))
6. **Given** the person keeps the text as it is, **when** the check runs again on the same text, **then** the finding is not asked again, while a skipped question is raised again. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [🔀 FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md))
7. **Given** `--format json`, **when** the check runs, **then** the questions are a list apart from the findings and nothing is asked. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [🔀 FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md))
8. **Given** the existing tests, **when** they run, **then** they pass as they are. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [🔀 FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md))

## 🚫 Out of scope

- The wording rules and measurable quality words, see [T3.33](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The glossary and drift check, see [T3.34](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- `spec impact`, see [T3.35](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The contradiction check, see [T3.36](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Change proposals as deltas, see [T3.37](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The structural checks of `spec check`, see [T3.07](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The ticket graph gives T3.32 the prerequisites T0.09 and T3.07; they are taken as merged on `develop`.
- The command name `hscaffold spec check`, the field names of E-F4-06 and the storage in `.hscaffold/clarifications/<run>.json` are Proposed in the specifications; the ticket takes them as written, to be confirmed by the owner.
- The options `n`, Enter and `s`, `k` of S-F4-02 are taken as the screen lists them; its wording is Proposed.
- The checks that raise questions come in T3.33 to T3.36; this ticket delivers the question, its listing, asking and recording, and is tested with a stand-in check.
