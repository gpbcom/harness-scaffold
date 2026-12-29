# 🎫 T9.55: Re-runs and plan checks

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.55](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates: every new epic starts
- **Epic:** [E9.7 The bootstrap harness's improvements in the engine](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements this repository's bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist

## 🔭 What it delivers

- A run started again on a plan approved again runs only the integrated tasks whose material fields changed, a wording fix running no task again and keeping the push approval, as [📌 REQ-T06-30 Only a material change of an approved task runs it again](../../specs/03-technical/t06-orchestrator/requirements/req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md).
- The digest of each task's material fields in the run journal, the field `tasks[].definition` of [🗃️ E-F5-03 Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).
- The resume of a run after a changed brief, running only the tasks whose material fields changed, as [📝 UC-F5-11 Resume a stopped run](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).
- The plan and ticket checks, the screens a ticket lists included, as [📝 UC-F5-01 Open a ticket from the roadmap](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md).
- The re-run and check rows of the parity checklist turned from `failing` to `carried`, as [📌 REQ-T06-19 The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md).

## 📚 Features, use cases and business rules

- [📝 UC-F5-01 Open a ticket from the roadmap](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md): "the ticket changes a screen of a project with a graphical interface: the template adds a `Screens touched` list of screen pages".
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md): "a task creates a module: its `interface` pins the module paths, classes, signatures and exceptions, and the tests and the code are written against that same text."
- [📝 UC-F5-11 Resume a stopped run](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md): "the person approves first", "then only the tasks whose material fields changed run again".
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md): "a plan changed after its approval needs a new one."
- [🗃️ E-F5-02 Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md): the task's fields, of which the material ones are digested.
- [🗃️ E-F5-03 Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md): "The SHA-256 of the task's material fields when it was approved: agent, files, interface, depends-on, done-when, the code in its brief".
- [📌 REQ-T06-30 Only a material change of an approved task runs it again](../../specs/03-technical/t06-orchestrator/requirements/req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md): "the orchestrator must run again every integrated task whose material fields changed since its integration, and only those".
- [📜 D63 The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): "Only a material change of an approved task runs it again", and "the screens a ticket lists".

## 🏗️ Technical pages it builds on

- [🏗️ Parity checklist](../../technical/parity.md#the-checklist): the rows of `TKT-11`, `TKT-21`, `check_plan.py`, `check_plan_paths.py` and `check_ticket.py` and the test each one names.
- [📌 REQ-T06-05 Journal and resume](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md): the skip of the integrated tasks, whose criterion 4 REQ-T06-30 refines.
- [📌 REQ-T06-10 Blocking findings reach the owners of their files](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): the path a fixer adds under its task's own folders.
- [📌 REQ-T06-19 The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): each row's test proves the engine's feature on a sample project.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's ticket modules, its run journal and their tests, and no front end.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run on the same input changes no file and does nothing twice (NFR-REL-01).
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the same files, bytes, output and exit code on Windows, macOS and Linux (NFR-PLAT-01).

## ☑️ Acceptance criteria

1. **Given** a task, **when** it is integrated and the journal is written, **then** the journal holds the digest of its material fields: `agent`, `files`, `interface`, `depends-on`, `done-when` and the code its brief quotes. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
2. **Given** an approved change that alters the material fields of an integrated task, such as its file list, **when** the run starts again, **then** only that task runs again, from the tree where the other tasks stand, and a task that depends on it and did not change is left to the done check. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
3. **Given** an approved change that alters only a task's title or the prose of its brief, **when** the run starts again, **then** no integrated task runs again and a push approval already given stays. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
4. **Given** an integrated task with no recorded digest, **when** the run starts again, **then** it runs again and the journal says why. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
5. **Given** a fixer that adds a new path under its task's own folders, **when** it is integrated, **then** the path joins the task's `files`, the event is recorded and the approval stays. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
6. **Given** a ticket's own document that a task's plan entry does not list, **when** a task's files, a fix or an adoption would give it to that task, **then** the run stops, names the file and the problem, and waits for a change the person approves. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
7. **Given** a run started again on an unchanged plan, **when** it runs, **then** it skips the integrated tasks as before. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
8. **Given** a plan whose tests task pins no interface, or whose brief cites without a link a path that is not there and that no task creates, **when** the plan is checked, **then** the tests task is refused and the path is named. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
9. **Given** a ticket whose sections are out of order, or a front-end ticket that lists no screen and gives no reason, **when** the ticket is checked, **then** the check reports the problem. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md))
10. **Given** the parity suite on a sample project, **when** the tests that the rows of `TKT-11`, `TKT-21`, `check_plan.py`, `check_plan_paths.py` and `check_ticket.py` name run on Windows, macOS and Linux, **then** they pass without an `xfail` mark and their rows read `carried`. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md), [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md))

## 🚫 Out of scope

- Proving a blocker claim and routing the other files of a hand-off, see [T9.56](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The start rule and groups, see [T9.57](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The reuse of a passed verdict, the confirm-only review and the explanation documents, see [T9.59](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The checks run again before the commit and the fix-up commit, see [T9.60](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The removal of the bootstrap harness, a step of its own, see [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 🧐 Assumptions

- REQ-T06-30 is marked proposed, waiting for the owner's confirmation of its "(Proposed)" items, among them the handling of a dependent task (criterion 2) and the `definition` field of E-F5-03. They are built as written.
- E-F5-03 says the digest is of the material fields when the task was approved, REQ-T06-30 that the journal holds it when the task is integrated. Both are read as one value: the approved definition, recorded at integration.
- The roadmap row names no parity row by name. The rows taken are `TKT-11` (re-runs), `TKT-21` (the screens a ticket lists) and the three plan and ticket check scripts. The row of `ticket_refs.py`, a sync of a ticket's specification links, is not a check and is not taken.
- Only the test each of these rows names is required to pass. Other `xfail` tests whose docstrings name `TKT-21` or `check_plan.py` (a required Playwright task, a base URL for Playwright, distinct image names, normalised file paths) state features the roadmap row does not, so they are not built here and keep their marks.
- The rule that a tests task with no interface is refused comes from the parity row's test. UC-F5-02 states that the interface of a task creating a module pins it, without naming the refusal.
- Criteria 5 and 6 of REQ-T06-30 may need changes under `src/hscaffold/engine/orchestrator/fix/`, which the roadmap gives to T9.56. The parity tests in `tests/e2e/parity/` and `docs/technical/parity.md` are also outside the area the roadmap row names, and are changed only for the rows of this ticket.
