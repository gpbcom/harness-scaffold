# 🎫 T3.37: Change proposals as deltas, opt-in

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.37](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.5 Specification safety checks](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the clarification question, the wording, glossary, drift, contradiction and measurability checks, `spec impact` and change proposals as deltas, all asking and never refusing

## 🔭 What it delivers

- The change proposal of [E-F4-05](../../specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md): ADDED, MODIFIED and REMOVED items against the living specifications, with its ticket, state and merge date, in `src/hscaffold/model/module/spec/change/`.
- The module that writes, checks, merges and archives a proposal, in `src/hscaffold/module/spec/change/`, as [UC-F4-11](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md) states: the check verifies that each MODIFIED and REMOVED ID exists and each ADDED ID is free, and runs the specification checks on the result as if merged; the merge shows a preview and writes only after the person confirms, then the proposal is archived.
- The opt-in: the commands work only when `specs.change-format` (Proposed) is `delta`; with the key absent, no command changes and a page is edited in place as before, as [BR-F4-11](../../specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md) states.
- A delta that contradicts a page is reported as a clarification question, the exit code unchanged.
- The tests in `tests/module/spec/change/`.

## 📚 Features, use cases and business rules

- [📝 UC-F4-11 Propose a change as a delta](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md)
- [📏 BR-F4-11 In-place editing stays the default](../../specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md)
- [🗃️ E-F4-05 Change proposal](../../specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md)
- [📏 BR-F4-02 IDs never change and are never reused](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📏 BR-F4-08 The semantic checks ask, and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `module/spec/` holds the specifications (F4), `model/` their models, and `command/` one Typer command class per command, holding no logic.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds commands and a module; the merge preview only has the layout of S-F3-01, which UC-F4-11 (listed above) marks Proposed and the roadmap row does not give to this ticket.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** `specs.change-format` unset, **when** `hscaffold spec change new` runs, **then** it refuses and names the key, and no file changes. ([📏 BR-F4-11](../../specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md), [📝 UC-F4-11](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md))
2. **Given** a proposal with a MODIFIED item whose ID does not exist, **when** `check` runs, **then** it exits 1 and names the item. ([📏 BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [📝 UC-F4-11](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md))
3. **Given** a valid proposal, **when** `merge` is confirmed, **then** the pages equal the proposal and the proposal is archived as merged. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F4-11](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md))
4. **Given** a living page changed after the proposal was written, **when** `merge` runs, **then** nothing is written and the page is named. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F4-11](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md))
5. **Given** no terminal and no `--yes`, **when** `merge` runs, **then** the preview is printed, nothing is written and the exit code is 1. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F4-11](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md))
6. **Given** a project with no `specs.change-format` that edits pages in place, **when** `spec check` runs, **then** nothing changes from today and no refusal is raised. ([📏 BR-F4-11](../../specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md), [📝 UC-F4-11](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md))
7. **Given** `specs.change-format: delta` and a delta that contradicts a page, **when** the check runs, **then** the contradiction is reported as a clarification question and the exit code is unchanged. ([📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [📝 UC-F4-11](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md))
8. **Given** the existing tests, **when** they run, **then** they pass as they are. ([📏 BR-F4-11](../../specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md), [📝 UC-F4-11](../../specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md))

## 🚫 Out of scope

- The clarification question and its listing, see [T3.32](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The structural checks of `spec check`, see [T3.07](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The wording and glossary checks, see [T3.33](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) and [T3.34](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- `spec impact`, see [T3.35](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Importing an OpenSpec change as a proposal, see [T7.01](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md).

## 🧐 Assumptions

- The ticket graph gives T3.37 the prerequisite T3.07; it is taken as merged on `develop`.
- The command names `hscaffold spec change new|check|merge|archive`, the key `specs.change-format`, the field names of E-F4-05 and the paths `docs/harness/changes/<ticket>.md` and `docs/harness/changes/archive/` are Proposed in the specifications; the ticket takes them as written, to be confirmed by the owner.
- The roadmap row says the contradiction report is a clarification question; the question model is delivered by T3.32, so this ticket uses it as T3.32 delivers it and is tested with a stand-in if T3.32 is not yet merged.
- The command class `src/hscaffold/command/spec/` for the `change` commands is not named in the roadmap row's paths; it is taken to follow the repository layout (one Typer class, no logic).
