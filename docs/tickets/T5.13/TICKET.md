# 🎫 T5.13: Specifications generated from `INTERVIEW.md` by writer and reviewer agents

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.13](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): review, push, groups, efficiency, specifications from the interview, workflows as data and parity
- **Epic:** [E5.3 Specifications from the interview](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the specifications of a project generated from `INTERVIEW.md` by writer and reviewer agents, through the page creation and the checks of P3

## 🔭 What it delivers

- `hscaffold spec generate --from INTERVIEW.md` (Proposed name) starts, through the orchestrator, spec-writer agents that create the pages of the project with `hscaffold spec new` (decisions, open questions, personas, capabilities, use cases, rules, entities, requirements and non-functional topics), each stating only what the record states, in `src/hscaffold/module/spec/generation/` and `src/hscaffold/command/spec/generate.py` with its tests in `tests/module/spec/generation/`, as [UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md) states.
- Spec-reviewer agents then read each page against the record, until `hscaffold spec check` prints nothing, as [UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md) states.
- The command runs only on a record the person confirmed, as [UC-F11-05](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) and [BR-F11-06](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md) state.
- A topic revisited rewrites only its new or changed answers (Proposed), as [UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md) states.
- The agents hand off through the worktrees of T5.03 and never commit, as the roadmap row states.

## 📚 Features, use cases and business rules

- [📝 UC-F4-04 Generate the specifications from the interview record](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)
- [📝 UC-F11-05 Review and confirm the interview record](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)
- [🔀 FL-F11-01 From the interview to the specifications](../../specs/02-functional/f11-requirements-interview/flows/fl-f11-01-from-the-interview-to-the-specifications.md)
- [📏 BR-F11-06 The interview record is the only input of the generated specifications](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [🗃️ E-F11-01 Interview record](../../specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [📌 REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)
- [📜 D30 A requirements interview skill whose record generates the specifications](../../specs/06-decisions/product/d30-requirements-interview-skill.md)

## 🏗️ Technical pages it builds on

- [🏗️ Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator): the orchestrator in `engine/orchestrator/` runs the writer and reviewer agents, each as a runnable built through its factory.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where `module/spec/generation/` and `command/spec/` sit.

## 🖥️ Screens touched

- ➖ The ticket touches no screen: the roadmap row builds a command and a module, and UC-F4-04 only names the existing report of S-F4-01 and the progress of the run.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications it follows give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a sample `INTERVIEW.md` that is confirmed and a stand-in AI tool, **when** `hscaffold spec generate --from INTERVIEW.md` runs, **then** each answer becomes a decision page and each open topic a question page, with the next free IDs, and `hscaffold spec check` exits zero. ([📏 BR-F11-06](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md), [📝 UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md))
2. **Given** a record the person has not confirmed, **when** the command runs, **then** it exits non-zero and generates nothing. ([📏 BR-F11-06](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md), [📝 UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md))
3. **Given** a generated page with a statement the record does not hold, **when** the reviewer stand-in reads it, **then** the page is refused. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md))
4. **Given** a generation that already ran, **when** the command runs a second time, **then** it changes nothing. ([📏 BR-F11-06](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md), [📝 UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md))
5. **Given** writer agents that hand off through worktrees, **when** the run ends, **then** no agent has committed and `INTERVIEW.md` is unchanged. ([📏 BR-F11-06](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md), [📝 UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md))

## 🚫 Out of scope

- The data model drafted from the personas and entities, see [T5.29](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The interview facilitation, see [T5.28](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The icons of generated documents, see [T5.30](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The interview record and the page creation and checks it builds on, see [P2](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md) and [P3](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).

## 🧐 Assumptions

- The command name `hscaffold spec generate --from` and its exit code 2 for an unconfirmed record are Proposed in the specifications. The ticket builds them as named and treats the exit code as non-zero only, as the roadmap row says.
- Rewriting only the new or changed answers of a revisited topic is Proposed, and is built as the conservative option of keeping existing pages and updating them from the record.
- The configuration key `specs.interview.record` (default `docs/INTERVIEW.md`) is a Proposed key and is read only if the plan needs it.
- The roadmap row names no budget and no screen, so none is claimed.
