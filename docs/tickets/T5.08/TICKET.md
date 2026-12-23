# 🎫 T5.08: Done check from the language packs

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.08](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15), no fixed dates (sprints are ordering groups): A ticket from planning to a passing done check, with no provider overloaded, and the interview facilitated
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## 🔭 What it delivers

- The done check: the checks that the language packs of the project declare, run by the engine on the ticket's own changes merged onto the base branch, as [UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) states.
- Each check run as a fixed command, its exit code deciding, as [REQ-T06-03](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) states.
- Each check's output kept as evidence in `docs/tickets/<ID>/tests-evidences/`, one text file per check, as UC-F5-05 lists under "Files written".
- The first failures reported precisely, with the file and line the tool reports, as UC-F5-05 states.
- The code is in `src/hscaffold/module/ticket/done/check/`, with its tests in `tests/module/ticket/done/check/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-05 One commit per ticket, with only its own files](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [📏 BR-F5-09 The machine is never saturated](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-03 Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [📌 REQ-T06-03 Fixed commands run by the engine, their exit code deciding](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)
- [📌 REQ-T02-02 Python pack: uv, ruff, mypy, pytest](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)
- [📌 REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)

## 🏗️ Technical pages it builds on

- [⚙️ T2 Language packs](../../specs/03-technical/t02-language-packs/README.md): the checks come from the packs' `checks(changed_paths)` operation (name, command, cost class), and the engine, not the pack, runs the commands ([I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)).
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `ticket/` is a folder of `module/`, "tickets: open, plan, run, verify, review, finish (F5)".

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the done check in the engine and prints its verdicts in the terminal. It builds no front end and no screen page.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a Python project and a TypeScript project, each with a valid ticket, **when** the done check runs, **then** the pack's linter, type check and tests run and pass, and their outputs are in `tests-evidences/`. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
2. **Given** a planted lint error, **when** the check runs, **then** it fails with the file and line. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
3. **Given** a check that exits non-zero, **when** the engine runs it, **then** its verdict is its exit code and its captured output is kept as evidence, with no agent in between. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
4. **Given** the ticket's own changes, **when** the check runs, **then** it runs on a clean tree beside the main checkout holding only those changes merged onto the base branch, and the tree is removed at the end. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
5. **Given** a tool missing from the machine, **when** the check runs, **then** no agent is called and the run stops naming the tool. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
6. **Given** Windows, macOS and Linux, **when** the check runs, **then** the same checks pass on each. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))

## 🚫 Out of scope

- Sending a failure back to the owner of its file, the fix rounds and the review, see [T5.09](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) and [T5.24](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Running the plan wave by wave, see [T5.07](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The one commit and its pull request, see [T5.10](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The Playwright tests of a ticket with a front end, which UC-F5-05 marks Proposed and the roadmap row does not give this ticket.

## 🧐 Assumptions

- The roadmap row delivers the checks, the evidence and the failure report; the fix rounds, the document checks of UC-F5-05 step 5 and the `hscaffold ticket check <ID>` command (marked Proposed) are not in its "Delivers" column, so they are left to later tickets.
- The pack interface (`checks`, `ToolchainCommand`) is marked Proposed in I-T02-01; this ticket uses it as written and, where the language packs are not yet built, takes the commands from a stand-in pack.
- "Three systems" is read as Windows, macOS and Linux, as UC-F5-05 acceptance criterion 7 states.
- No non-functional page gives this ticket a measure, so none is listed.
