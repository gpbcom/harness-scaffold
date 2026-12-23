# 🎫 T5.11: Groups of tickets and the start rule

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.11](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## 🔭 What it delivers

- `hscaffold ticket plan` and `hscaffold ticket run` with a group of references: a ticket, an epic or a phase, or several. The group is planned at once and approved once, as [UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md) and [FL-F5-03](../../specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md) state.
- The start rule: a ticket starts when each prerequisite is done and no open ticket or live run is on the same areas or files, as [BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) states. Done tickets are left out.
- A ticket that shares only mergeable files with a ticket not merged yet starts at once, in its own worktree and on its own branch, as [D52](../../specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md) decides.
- Each language pack declares its mergeable files with `mergeable_files()` (Proposed name), optional and empty by default, as [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) states. The Python and TypeScript packs declare theirs.
- The ticket graph of the roadmap is read from the roadmap's files.
- The code is in `src/hscaffold/module/ticket/group/`, `src/hscaffold/module/ticket/start/rule/`, `src/hscaffold/command/ticket.py`, `src/hscaffold/extension/pack/pack.py`, `src/hscaffold/extension/pack/python/python.py` and `src/hscaffold/extension/pack/typescript/typescript.py`, with its tests in `tests/module/ticket/group/`, `tests/module/ticket/start/rule/` and `tests/contract/language/pack/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📝 UC-F5-09 Plan and run a group of tickets](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [🔀 FL-F5-03 Run a group of tickets](../../specs/02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📏 BR-F5-09 The machine is never saturated](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [📏 BR-F5-05 One commit per ticket, with only its own files](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [📜 D52 Tickets that share only mergeable files run at once](../../specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)
- [📜 D33 As many tickets at once as allowed, the cap set by the team](../../specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)
- [📜 D48 Each ticket names its real prerequisites](../../specs/06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the optional `mergeable_files()` operation (Proposed), each file a `list` or `generated`, empty by default.
- [📌 REQ-T06-08 Limits on agents, CPU and memory](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md): no new ticket starts while the machine is over its limits.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): where the group and start rule code sit in the layers.

## 🖥️ Screens touched

- ➖ No screen: the group commands print terminal output and build no screen page of `docs/specs/`.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): no more than 8 agents run at once across the running tickets, and heavy steps wait for a free slot (NFR-PERF-07).

## ☑️ Acceptance criteria

1. **Given** a sample roadmap and a group of five tickets with two on the same source file, **when** the group runs, **then** the two are never running together. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
2. **Given** two tickets that share only the manifest, **when** the group runs, **then** both run at once, each in its own worktree, each ends in its own commit and pull request, and the manifest holds the lines of both once both are merged. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
3. **Given** a third ticket that also shares a source file with one of them, **when** the group runs, **then** it is held. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
4. **Given** a ticket whose prerequisite is not done, **when** the group runs, **then** it is held with the prerequisite named, and starts when the prerequisite is done. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
5. **Given** a done ticket in the group, **when** the group is planned and run, **then** it is skipped. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
6. **Given** the same references, **when** the commands run again, **then** no plan is written and no ticket is started twice. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
7. **Given** a reference that is unknown, **when** the group is resolved, **then** the engine names it and starts nothing. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
8. **Given** a group of tickets, **when** `hscaffold ticket approve <refs>` runs, **then** only plans that pass their check are approved, after the person confirms. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
9. **Given** a language pack that declares no mergeable file, **when** the start rule runs, **then** its manifest keeps the lock, and a `README.md` and a generated file are mergeable in every project. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))

## 🚫 Out of scope

- The verified assignee before a ticket is planned or run, see [T5.23](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Opening and planning one ticket, see [T5.06](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- Running one ticket and integrating its patches, see [T5.07](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- One commit and its pull request, see [T5.10](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The limits on agents, CPU and memory themselves, see [T5.05](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).

## 🧐 Assumptions

- UC-F5-09, BR-F5-08, FL-F5-03 and I-T02-01 are Proposed, so the ticket keeps their wording until the owner confirms it, and `mergeable_files()` is a Proposed name.
- The roadmap row names UC-F5-09, FL-F5-03, BR-F5-08, D52 and I-T02-01. BR-F5-09, BR-F5-05, E-F5-01, D33, D48 and REQ-T06-08 are linked because those pages cite them for the start rule, the machine limits and one commit per ticket.
- `hscaffold ticket approve` and `hscaffold ticket next` are named by UC-F5-09 (`next` Proposed); the roadmap row names only `plan` and `run`, so `approve` is a criterion and `next` is not.
- The mergeable lists of the Python (`pyproject.toml`, `uv.lock`, `mkdocs.yml`) and TypeScript (`package.json`, `pnpm-lock.yaml`) packs are Proposed in D52 and kept as such.
- A ticket that shares a mergeable file with a prerequisite finished but not merged yet is held until it is merged (Proposed in BR-F5-08).
- The verified assignee of BR-F5-11 is T5.23's: this ticket's start rule does not check it.
- The ticket builds terminal output with no front end, so TKT-21 does not apply.
- The `tickets.max-running` cap of D33 is Proposed and is not a criterion here.
