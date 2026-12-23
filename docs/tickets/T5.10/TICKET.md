# 🎫 T5.10: Finish: one commit and its pull request

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.10](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): review, push, groups, efficiency, specifications from the interview, workflows as data and parity
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator, from open and plan to run, check, review, push approval and finish

## 🔭 What it delivers

- After the approval, `hscaffold ticket run <ID>` again makes one commit with only the ticket's files, in `src/hscaffold/module/ticket/finish/` with its tests in `tests/module/ticket/finish/`, as [UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md) and [BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md) state.
- It opens the ticket's pull request through the Git host adapter, with the automerge label where the host has it, as [the Git host interface](../../technical/interfaces/git-host.md#operations) lists. The pull request is never merged by an agent.
- Running it again changes nothing, as [UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F5-08 Finish a ticket with one commit and its pull request](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)
- [📝 UC-F5-07 Review the code and approve the push](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📏 BR-F5-05 One commit per ticket, with only its own files](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [📏 BR-F5-07 A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-03 Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📌 REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
- [📌 REQ-T08-01 Credentials in the operating system's keyring](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)

## 🏗️ Technical pages it builds on

- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations): `push`, `open_pull_request`, `label_pull_request` and `enable_automerge` are what the finish step calls, and `merge_pull_request` is reserved to a person.
- [🏗️ Architecture](../../technical/architecture.md): the orchestrator and the layers the finish step sits in.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): the folders of `src/hscaffold/` where `module/ticket/finish/` sits.

## 🖥️ Screens touched

- ➖ No screen: UC-F5-08 names none, since the command prints the commit and the address of the pull request.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications it follows give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a sample repository and a stand-in host, **when** the run finishes an approved ticket, **then** one commit exists whose files are exactly the ticket's and the adapter is called once to open the pull request. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
2. **Given** a file outside the ticket's list modified in the checkout, **when** the run finishes, **then** that file is not committed and the run names it. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
3. **Given** the run is repeated on a finished ticket, **when** it runs again, **then** nothing changes and no second pull request is opened. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
4. **Given** a push that failed once, **when** the run is repeated, **then** the existing commit is pushed and no second commit is made. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
5. **Given** a plain Git project, **when** the run finishes, **then** the branch is pushed and the output says no pull request was opened. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
6. **Given** any agent, **when** it tries to merge or push to a long-lived branch, **then** the engine refuses. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
7. **Given** a development branch that moved since the ticket began, **when** the run finishes, **then** the commit sits on top of it with the generated files regenerated and is still the only commit of the ticket. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
8. **Given** the `Push` line still says awaiting, **when** the run starts, **then** nothing is committed. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md))

## 🚫 Out of scope

- Pushing a branch with its pull request as a standalone command, see [T6.04](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).
- The review and the person's push approval, see [T5.09](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Groups of tickets and the start rule, see [T5.11](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The roadmap row says the pull request is opened "through the Git host adapter", and the adapter, its credentials and the board card belong to T3, T4 and P6. The ticket calls the adapter interface as it stands and moves no card.
- The key `git.pull-request.labels` (default `automerge`) and the rebuild of the commit on `origin/develop` with regenerated files are Proposed or detailed only in UC-F5-08. The ticket builds what the row and the use case state, and settles the rest in the plan.
- The `integrator` agent that resolves other conflicts at the rebuild is not named in the roadmap row. The conservative option is to stop and report such a conflict if the agent is not available.
