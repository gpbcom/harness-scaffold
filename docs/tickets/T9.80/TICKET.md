# 🎫 T9.80: The open tickets of another harness carried over

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.80](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s35) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S35](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s35), no fixed dates: every command a person runs a skill, a project's pages kept in step with its code, and a project moved with its pages and its tickets
- **Epic:** [E9.12 Moving a project with its specifications and its tickets](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): existing specifications converted to the engine's format without loss, and the open tickets of the harness the engine was made from carried over at the step they reached

## 🔭 What it delivers

- The command `hscaffold adopt --tickets` (Proposed name), which reads the ticket folders and the run state of `erp_harness` and of this repository's bootstrap harness, as [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md).
- The engine's run journals for the carried tickets, each plan, approval, verdict and card kept, as [🗃️ E-F5-03](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).
- A refusal while a run is live, or when a plan would change in meaning, as [📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md).
- The exception that keeps a carried plan approved, as [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md).

## 📚 Features, use cases and business rules

- [📝 UC-F2-10: Carry the open tickets of another harness over](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md): "Every open ticket goes on with the engine from the exact step it had reached".
- [📏 BR-F2-09: Moving onto the engine never restarts a ticket](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md): "none is planned, approved, built or reviewed again because of the move".
- [📝 UC-F5-03: Approve a plan](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md): a plan carried over from another harness does not void the approval "when the plan means the same".
- [📜 D69: A seamless move of SimpleERP onto the engine](../../specs/06-decisions/product/d69-a-seamless-move-of-simpleerp-onto-the-engine.md): the open tickets are "Carried over at the step they reached, only live runs ending first".
- [📝 UC-F5-11: Resume a stopped run](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md): a ticket stopped partway "resumes at the first wave with work left".
- [📝 UC-F5-08: Finish a ticket with one commit and its pull request](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md): how the engine finishes a ticket that awaits its code review or has its push approved.
- [🗃️ E-F5-01: Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md): the ticket whose state is read and mapped.
- [🗃️ E-F5-02: Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md): the plan compared before and after: "the same tasks, files, dependencies, briefs and acceptance".
- [🗃️ E-F5-03: Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md): stored in `.git/hscaffold/<ID>/state.json`, "written atomically after each change".
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md): the preview is confirmed before anything is written.
- [📏 BR-F2-01: Adoption changes no existing file without a backup and a confirmation](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md): the ticket folders and the run state are backed up first.
- [📌 REQ-T01-03: Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): run again, the command does nothing for a ticket already carried over.
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): no agent gives or carries an approval.

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#tree): the `adoption/` folders of the layers, and a `command/` that holds no logic.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): each layer uses only the ones below it.

## 🖥️ Screens touched

- [🖥️ S-F3-01: Upgrade preview](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md): the terminal preview of the carry-over has the same shape.

## 📊 Budgets touched

- [⏱️ Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run changes no file, no half-written file after an interrupted run, and a second-run test for the command.
- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the command behaves the same and is tested on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a sample repository with one ticket in each state (not planned, awaiting approval, approved and not started, stopped partway, awaiting the code review or push approved, pull request open), **when** the carry-over is confirmed, **then** each is in the same state and its next command succeeds. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
2. **Given** an approved plan, **when** it is carried over, **then** it is still approved by the same person and no new approval is asked for. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
3. **Given** a ticket stopped with 3 tasks of 5 integrated, **when** it runs again, **then** only the 2 others run. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
4. **Given** a ticket awaiting its code review, **when** it is carried over, **then** `git status` and `git diff` give the same output for its files as before, its ticket folder aside. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
5. **Given** a board, **when** the carry-over ends, **then** it has the same number of issues and cards, in the same columns, and a ticket with no card or two is listed for the person, no card created or closed. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
6. **Given** a live run, **when** the command runs without `--dry-run`, **then** it names the run and its ticket, writes nothing, does not disturb the run and exits with 1. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
7. **Given** a ticket that cannot be read, **when** the command ends, **then** it is named with the file and line, no ticket changed and the exit code is 1. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
8. **Given** a plan that would not mean the same after the carry-over, **when** the command checks it, **then** the ticket and the field are named, nothing is written and the exit code is 1. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
9. **Given** open tickets, **when** the command runs with `--dry-run`, even while tickets run, **then** it shows one line per open ticket with its state before, its state after and its next command, writes nothing and exits with 0; with no network, the cards and pull requests are listed as not checked. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
10. **Given** a confirmed preview, **when** the engine applies it, **then** it backs up the ticket folders and the run state, writes the journals and adds one event to each `PROGRESS.md` with the time and the person, and the report gives the time the carry-over took. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
11. **Given** a write that fails while the carry-over is applied, **when** the command ends, **then** the backups are restored and the other harness still works. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))
12. **Given** a carry-over that has ended, **when** the command runs a second time, **then** no file changes. ([📏 BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [📝 UC-F2-10](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md))

## 🚫 Out of scope

- The conversion of existing specifications to the engine's format and the rewriting of the links in the plans, see [T9.79](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s35).
- The rehearsal of SimpleERP's switch and the switch itself (T10.07 and T10.03), see [P10](../../specs/00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md).
- The publication of 1.0.0, see [T9.70](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s36).

## 🧐 Assumptions

- The items the specifications mark "(Proposed)" (the command name, its `--dry-run` and `--yes` options, serving this repository's bootstrap harness too, and the status of the use case and the rule) still wait for the owner's confirmation and are built as written.
- No specification gives the format of the run state, approvals and verdicts of `erp_harness` or of the bootstrap harness, and `erp_harness` is not in this repository: the ticket reads the formats of the bootstrap harness in `.claude/scripts/`, takes `erp_harness` to write the same ones (D69 states only that the ticket format is the same), and treats anything it does not recognise as a ticket that cannot be read, writing nothing.
- The use case names `harness.yaml`'s `tickets.folder`, which the configuration page and the model of `tickets` do not have: the plan adds no more than this command needs and keeps `docs/tickets/` as the default.
- The specifications do not say what `--yes` may skip or how an agent is told apart: `--yes` skips only the confirmation of the preview, never gives or carries an approval, and stays refused wherever the engine already refuses a person-only action.
- The specifications give no exit code for a preview the person does not confirm: nothing is written, and the command follows the engine's existing convention for a declined preview.
